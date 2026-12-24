from datetime import date
from decimal import Decimal
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from .models import AdoptionApplication, BlogPost, Donation, Expense, Pet


class ShelterModelsAndValidatorsTests(TestCase):
    def setUp(self):
        self.pet = Pet.objects.create(
            name='Рекс',
            species='dog',
            age='2 года',
            character='Дружелюбный и спокойный',
            description='Полностью привит, отлично ходит на поводке.',
            status='looking',
        )

    def test_phone_validator_rejects_invalid_phone(self):
        app = AdoptionApplication(
            pet=self.pet,
            full_name='Иван Петров',
            phone='abc123',
            email='ivan@example.com',
            housing_conditions='Квартира в собственности',
            experience='Был опыт содержания собак более 5 лет.',
        )
        with self.assertRaises(ValidationError):
            app.full_clean()

    def test_donation_amount_validator_rejects_zero_or_negative(self):
        donation = Donation(donor_name='Тест', amount=Decimal('0.00'))
        with self.assertRaises(ValidationError):
            donation.full_clean()

    def test_pet_name_min_length_validator(self):
        pet = Pet(
            name='А',
            species='cat',
            age='1 год',
            character='Ласковый',
            description='Хороший кот ищет добрую семью.',
        )
        with self.assertRaises(ValidationError):
            pet.full_clean()


class ShelterViewsAndAuthTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='elena',
            email='elena@example.com',
            password='User12345!',
            first_name='Елена',
            last_name='Соколова',
        )
        self.admin = User.objects.create_user(
            username='admin',
            email='admin@example.com',
            password='Admin12345!',
            is_staff=True,
            is_superuser=True,
        )
        self.pet = Pet.objects.create(
            name='Мурка',
            species='cat',
            age='1 год',
            character='Спокойная, приучена к лотку',
            description='Стерилизована, привита, ищет спокойный дом.',
            status='looking',
        )
        BlogPost.objects.create(
            title='Адаптация питомца',
            slug='adaptaciya-pitomca',
            content='Подробная статья о первых днях питомца из приюта в новом доме.',
        )

    def test_public_pages_return_200(self):
        for url in [
            reverse('home'),
            reverse('pet_list'),
            reverse('pet_detail', args=[self.pet.pk]),
            reverse('donate'),
            reverse('blog_list'),
            reverse('blog_detail', args=['adaptaciya-pitomca']),
        ]:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200)

    def test_protected_routes_redirect_anonymous(self):
        for url in [reverse('profile'), reverse('adopt_general'), reverse('dashboard')]:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 302)
            self.assertIn('/login/', response.url)

    def test_authenticated_user_can_submit_adoption_and_see_in_profile(self):
        self.client.login(username='elena', password='User12345!')
        response = self.client.post(reverse('adopt_pet', args=[self.pet.pk]), {
            'pet': self.pet.pk,
            'full_name': 'Елена Соколова',
            'phone': '+7 (999) 123-45-67',
            'email': 'elena@example.com',
            'housing_conditions': 'Собственная двухкомнатная квартира',
            'experience': 'Ранее жила кошка 10 лет, знаю все особенности ухода.',
        })
        self.assertRedirects(response, reverse('profile'))
        self.assertEqual(AdoptionApplication.objects.count(), 1)
        app = AdoptionApplication.objects.first()
        self.assertEqual(app.user, self.user)

        profile_resp = self.client.get(reverse('profile'))
        self.assertContains(profile_resp, 'Мурка')

    def test_custom_dashboard_access_and_moderation(self):
        app = AdoptionApplication.objects.create(
            user=self.user,
            pet=self.pet,
            full_name='Елена Соколова',
            phone='+79991234567',
            email='elena@example.com',
            housing_conditions='Квартира',
            experience='Есть опыт содержания кошек более 5 лет.',
        )

        # Обычный пользователь не должен попасть в /dashboard/
        self.client.login(username='elena', password='User12345!')
        resp_user = self.client.get(reverse('dashboard'))
        self.assertEqual(resp_user.status_code, 302)

        # Администратор модерирует заявку -> питомец становится "adopted"
        self.client.login(username='admin', password='Admin12345!')
        resp_admin = self.client.post(reverse('dashboard'), {
            'action': 'moderate_application',
            'app_id': app.pk,
            'status': 'approved',
            'admin_note': 'Ждём на знакомство в субботу.',
        })
        self.assertEqual(resp_admin.status_code, 302)
        app.refresh_from_db()
        self.pet.refresh_from_db()
        self.assertEqual(app.status, 'approved')
        self.assertEqual(self.pet.status, 'adopted')

    def test_finance_balance_calculation(self):
        Donation.objects.create(donor_name='Анна', amount=Decimal('3000.00'), is_confirmed=True)
        Expense.objects.create(title='Корм', category='food', amount=Decimal('1200.00'), spent_at=date(2026, 12, 1))
        response = self.client.get(reverse('donate'))
        self.assertEqual(response.context['balance'], Decimal('1800.00'))
