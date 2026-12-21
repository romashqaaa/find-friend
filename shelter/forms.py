from django import forms
from .models import AdoptionApplication, Donation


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
                'placeholder': 'Расскажите о вашем опыте, графике и почему выбрали именно этого питомца'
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

    def clean_amount(self):
        amount = self.cleaned_data['amount']
        if amount <= 0:
            raise forms.ValidationError('Сумма пожертвования должна быть больше нуля.')
        return amount
