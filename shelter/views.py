from django.contrib import messages
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render
from .forms import AdoptionApplicationForm, DonationForm
from .models import BlogPost, Donation, Expense, Pet, RescueStory


def home(request):
    stories = RescueStory.objects.filter(is_published=True)[:3]
    featured_pets = Pet.objects.filter(status='looking')[:6]
    spotlight_pet = featured_pets.first()
    adopted_count = Pet.objects.filter(status='adopted').count()
    looking_count = Pet.objects.filter(status='looking').count()
    treatment_count = Pet.objects.filter(status='treatment').count()
    latest_posts = BlogPost.objects.filter(is_published=True)[:2]

    return render(request, 'shelter/home.html', {
        'stories': stories,
        'featured_pets': featured_pets,
        'spotlight_pet': spotlight_pet,
        'adopted_count': adopted_count,
        'looking_count': looking_count,
        'treatment_count': treatment_count,
        'latest_posts': latest_posts,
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


def adopt_pet(request, pet_id=None):
    initial = {}
    selected_pet = None
    if pet_id:
        selected_pet = get_object_or_404(Pet, pk=pet_id, status='looking')
        initial['pet'] = selected_pet

    if request.method == 'POST':
        form = AdoptionApplicationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(
                request,
                'Анкета принята. Куратор приюта свяжется с вами в течение 24 часов для знакомства.'
            )
            return redirect('pet_list')
    else:
        form = AdoptionApplicationForm(initial=initial)

    return render(request, 'shelter/adopt_form.html', {
        'form': form,
        'selected_pet': selected_pet,
    })


def donate(request):
    if request.method == 'POST':
        form = DonationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Спасибо за поддержку. Ваше пожертвование отражено в отчёте приюта.')
            return redirect('donate')
    else:
        form = DonationForm()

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
    other_posts = BlogPost.objects.filter(is_published=True).exclude(pk=post.pk)[:2]
    return render(request, 'shelter/blog_detail.html', {
        'post': post,
        'other_posts': other_posts,
    })
