from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User
from .models import AdoptionApplication, Donation, Expense, Pet


class UserRegisterForm(UserCreationForm):
    email = forms.EmailField(
        label='E-mail',
        required=True,
        widget=forms.EmailInput(attrs={'placeholder': 'name@example.com'}),
    )
    first_name = forms.CharField(
        label='Имя',
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={'placeholder': 'Анна'}),
    )
    last_name = forms.CharField(
        label='Фамилия',
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={'placeholder': 'Иванова'}),
    )

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('Пользователь с таким E-mail уже зарегистрирован.')
        return email


class UserLoginForm(AuthenticationForm):
    username = forms.CharField(
        label='Логин',
        widget=forms.TextInput(attrs={'placeholder': 'Ваш логин'}),
    )
    password = forms.CharField(
        label='Пароль',
        widget=forms.PasswordInput(attrs={'placeholder': 'Введите пароль'}),
    )


class AdoptionApplicationForm(forms.ModelForm):
    class Meta:
        model = AdoptionApplication
        fields = ['pet', 'full_name', 'phone', 'email', 'housing_conditions', 'experience']
        widgets = {
            'full_name': forms.TextInput(attrs={'placeholder': 'Иванова Анна Сергеевна'}),
            'phone': forms.TextInput(attrs={'placeholder': '+7 (999) 000-00-00'}),
            'email': forms.EmailInput(attrs={'placeholder': 'name@example.com'}),
            'housing_conditions': forms.TextInput(attrs={'placeholder': 'Собственная квартира, сетки на окнах'}),
            'experience': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Расскажите о вашем опыте, графике и почему выбрали именно этого питомца',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['pet'].queryset = self.fields['pet'].queryset.filter(status='looking')
        self.fields['pet'].empty_label = 'Выберите подопечного'


class DonationForm(forms.ModelForm):
    class Meta:
        model = Donation
        fields = ['donor_name', 'email', 'amount', 'comment']
        widgets = {
            'donor_name': forms.TextInput(attrs={'placeholder': 'Ваше имя или «Аноним»'}),
            'email': forms.EmailInput(attrs={'placeholder': 'Для квитанции (необязательно)'}),
            'amount': forms.NumberInput(attrs={'placeholder': '1000', 'min': '1', 'step': '50'}),
            'comment': forms.TextInput(attrs={'placeholder': 'Например: на корм или лечение'}),
        }


class PetManageForm(forms.ModelForm):
    class Meta:
        model = Pet
        fields = ['name', 'species', 'age', 'character', 'description', 'photo', 'status']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }


class ExpenseManageForm(forms.ModelForm):
    class Meta:
        model = Expense
        fields = ['title', 'category', 'amount', 'spent_at', 'description']
        widgets = {
            'spent_at': forms.DateInput(attrs={'type': 'date'}),
            'description': forms.Textarea(attrs={'rows': 2}),
        }
