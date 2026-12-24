from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render
from .forms import (
    AdoptionApplicationForm,
    DonationForm,
    ExpenseManageForm,
    PetManageForm,
    UserLoginForm,
    UserRegisterForm,
)
from .models import AdoptionApplication, BlogPost, Donation, Expense, Pet, RescueStory


def is_staff_user(user):
    return user.is_authenticated and user.is_staff


# ---------------- ПУБЛИЧНАЯ ЧАСТЬ ----------------

def home(request):
    stories = RescueStory.objects.filter(is_published=True)[:3]
    featured_pets = Pet.objects.filter(status='looking')[:6]
    spotlight_pet = featured_pets.first()
    adopted_count = Pet.objects.filter(status='adopted').count()
    looking_count = Pet.objects.filter(status='looking').count()
    treatment_count = Pet.objects.filter(status='treatment').count()

    return render(request, 'shelter/home.html', {
        'stories': stories,
        'featured_pets': featured_pets,
        'spotlight_pet': spotlight_pet,
        'adopted_count': adopted_count,
        'looking_count': looking_count,
        'treatment_count': treatment_count,
    })


def pet_list(request):
    pets = Pet.objects.all()
    species = request.GET.get('species', '')
    status = request.GET.get('status', '')
    if species in ('cat', 'dog'):
        pets = pets.filter(species=species)
    if status in ('looking', 'treatment', 'adopted'):
        pets = pets.filter(status=status)
    return render(request, 'shelter/pet_list.html', {
        'pets': pets,
        'current_species': species,
        'current_status': status,
        'total_count': pets.count(),
    })


def pet_detail(request, pk):
    pet = get_object_or_404(Pet, pk=pk)
    other_pets = Pet.objects.filter(status='looking').exclude(pk=pk)[:3]
    return render(request, 'shelter/pet_detail.html', {
        'pet': pet,
        'other_pets': other_pets,
    })


@login_required
def adopt_pet(request, pet_id=None):
    initial = {
        'full_name': request.user.get_full_name() or request.user.username,
        'email': request.user.email,
    }
    selected_pet = None
    if pet_id:
        selected_pet = get_object_or_404(Pet, pk=pet_id, status='looking')
        initial['pet'] = selected_pet

    if request.method == 'POST':
        form = AdoptionApplicationForm(request.POST)
        if form.is_valid():
            application = form.save(commit=False)
            application.user = request.user
            application.save()
            messages.success(
                request,
                'Анкета принята! Статус рассмотрения можно отслеживать в личном кабинете.'
            )
            return redirect('profile')
    else:
        form = AdoptionApplicationForm(initial=initial)

    return render(request, 'shelter/adopt_form.html', {
        'form': form,
        'selected_pet': selected_pet,
    })


def donate(request):
    initial = {}
    if request.user.is_authenticated:
        initial['donor_name'] = request.user.get_full_name() or request.user.username
        initial['email'] = request.user.email

    if request.method == 'POST':
        form = DonationForm(request.POST)
        if form.is_valid():
            donation = form.save(commit=False)
            if request.user.is_authenticated:
                donation.user = request.user
            donation.save()
            messages.success(request, 'Спасибо за поддержку. Ваше пожертвование отражено в отчёте приюта.')
            return redirect('donate')
    else:
        form = DonationForm(initial=initial)

    total_donations = Donation.objects.filter(is_confirmed=True).aggregate(s=Sum('amount'))['s'] or 0
    total_expenses = Expense.objects.aggregate(s=Sum('amount'))['s'] or 0
    recent_donations = Donation.objects.filter(is_confirmed=True)[:8]
    recent_expenses = Expense.objects.all()[:5]

    return render(request, 'shelter/donate.html', {
        'form': form,
        'total_donations': total_donations,
        'total_expenses': total_expenses,
        'balance': total_donations - total_expenses,
        'recent_donations': recent_donations,
        'recent_expenses': recent_expenses,
    })


def blog_list(request):
    posts = BlogPost.objects.filter(is_published=True)
    return render(request, 'shelter/blog_list.html', {'posts': posts})


def blog_detail(request, slug):
    post = get_object_or_404(BlogPost, slug=slug, is_published=True)
    return render(request, 'shelter/blog_detail.html', {'post': post})


# ---------------- АВТОРИЗАЦИЯ И ЛИЧНЫЙ КАБИНЕТ ----------------

def register_view(request):
    if request.user.is_authenticated:
        return redirect('profile')
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Добро пожаловать, {user.first_name or user.username}!')
            return redirect('profile')
    else:
        form = UserRegisterForm()
    return render(request, 'shelter/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('profile')
    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            next_url = request.GET.get('next') or request.POST.get('next') or 'profile'
            return redirect(next_url)
    else:
        form = UserLoginForm()
    return render(request, 'shelter/login.html', {'form': form, 'next': request.GET.get('next', '')})


@login_required
def logout_view(request):
    logout(request)
    messages.success(request, 'Вы вышли из учётной записи.')
    return redirect('home')


@login_required
def profile_view(request):
    applications = AdoptionApplication.objects.filter(user=request.user).select_related('pet')
    donations = Donation.objects.filter(user=request.user)
    return render(request, 'shelter/profile.html', {
        'applications': applications,
        'donations': donations,
    })


# ---------------- СОБСТВЕННАЯ АДМИН-ПАНЕЛЬ (/dashboard/) ----------------

@user_passes_test(is_staff_user, login_url='login')
def dashboard_view(request):
    tab = request.GET.get('tab', 'pets')
    pet_form = PetManageForm()
    expense_form = ExpenseManageForm()

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'add_pet':
            tab = 'pets'
            pet_form = PetManageForm(request.POST, request.FILES)
            if pet_form.is_valid():
                pet_form.save()
                messages.success(request, 'Карточка питомца добавлена.')
                return redirect('/dashboard/?tab=pets')

        elif action == 'update_pet_status':
            pet = get_object_or_404(Pet, pk=request.POST.get('pet_id'))
            new_status = request.POST.get('status')
            if new_status in dict(Pet.STATUS_CHOICES):
                pet.status = new_status
                pet.save()
                messages.success(request, f'Статус питомца «{pet.name}» обновлён.')
            return redirect('/dashboard/?tab=pets')

        elif action == 'delete_pet':
            pet = get_object_or_404(Pet, pk=request.POST.get('pet_id'))
            pet.delete()
            messages.success(request, 'Карточка питомца удалена.')
            return redirect('/dashboard/?tab=pets')

        elif action == 'moderate_application':
            app = get_object_or_404(AdoptionApplication, pk=request.POST.get('app_id'))
            new_status = request.POST.get('status')
            note = request.POST.get('admin_note', '').strip()
            if new_status in dict(AdoptionApplication.STATUS_CHOICES):
                app.status = new_status
                app.admin_note = note
                app.save()
                if new_status == 'approved':
                    app.pet.status = 'adopted'
                    app.pet.save()
                messages.success(request, f'Анкета от {app.full_name} обновлена.')
            return redirect('/dashboard/?tab=applications')

        elif action == 'add_expense':
            tab = 'finance'
            expense_form = ExpenseManageForm(request.POST)
            if expense_form.is_valid():
                expense_form.save()
                messages.success(request, 'Расход добавлен в финансовый учёт.')
                return redirect('/dashboard/?tab=finance')

    total_donations = Donation.objects.filter(is_confirmed=True).aggregate(s=Sum('amount'))['s'] or 0
    total_expenses = Expense.objects.aggregate(s=Sum('amount'))['s'] or 0

    return render(request, 'shelter/dashboard.html', {
        'tab': tab,
        'pets': Pet.objects.all(),
        'applications': AdoptionApplication.objects.select_related('pet', 'user').all(),
        'donations': Donation.objects.all(),
        'expenses': Expense.objects.all(),
        'pet_form': pet_form,
        'expense_form': expense_form,
        'total_donations': total_donations,
        'total_expenses': total_expenses,
        'balance': total_donations - total_expenses,
        'pet_status_choices': Pet.STATUS_CHOICES,
        'app_status_choices': AdoptionApplication.STATUS_CHOICES,
    })
