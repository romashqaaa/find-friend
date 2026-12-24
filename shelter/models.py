from decimal import Decimal
from django.conf import settings
from django.core.validators import (
    MaxValueValidator,
    MinLengthValidator,
    MinValueValidator,
    RegexValidator,
)
from django.db import models

phone_validator = RegexValidator(
    regex=r'^\+?[0-9\s\-\(\)]{10,20}$',
    message='Введите корректный номер телефона (от 10 до 20 символов, например +7 (999) 123-45-67).',
)


class Pet(models.Model):
    SPECIES_CHOICES = [
        ('dog', 'Собака'),
        ('cat', 'Кошка'),
    ]
    STATUS_CHOICES = [
        ('looking', 'Ищет дом'),
        ('treatment', 'На лечении'),
        ('adopted', 'Усыновлён'),
    ]

    name = models.CharField(
        'Кличка',
        max_length=100,
        validators=[MinLengthValidator(2, message='Кличка должна содержать не менее 2 символов.')],
    )
    species = models.CharField('Вид', max_length=10, choices=SPECIES_CHOICES)
    age = models.CharField('Возраст', max_length=50, help_text='Например: 2 года или 5 месяцев')
    character = models.CharField(
        'Характер',
        max_length=255,
        validators=[MinLengthValidator(5, message='Опишите характер подробнее (от 5 символов).')],
    )
    description = models.TextField(
        'Подробная анкета',
        validators=[MinLengthValidator(10, message='Подробная анкета должна содержать не менее 10 символов.')],
    )
    photo = models.ImageField('Фотография', upload_to='pets/', blank=True, null=True)
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='looking')
    created_at = models.DateTimeField('Дата добавления', auto_now_add=True)

    class Meta:
        verbose_name = 'Питомец'
        verbose_name_plural = 'Питомцы'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.name} ({self.get_species_display()}) — {self.get_status_display()}'


class RescueStory(models.Model):
    title = models.CharField('Заголовок истории', max_length=150)
    pet = models.ForeignKey(
        Pet,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='Связанный питомец',
    )
    summary = models.TextField(
        'История спасения',
        validators=[MinLengthValidator(15, message='Текст истории должен содержать не менее 15 символов.')],
    )
    photo = models.ImageField('Фото', upload_to='stories/', blank=True, null=True)
    date_rescued = models.DateField('Дата спасения')
    is_published = models.BooleanField('Показывать на главной', default=True)

    class Meta:
        verbose_name = 'История спасения'
        verbose_name_plural = 'Истории спасения'
        ordering = ['-date_rescued']

    def __str__(self):
        return self.title


class AdoptionApplication(models.Model):
    STATUS_CHOICES = [
        ('new', 'Новая'),
        ('review', 'На рассмотрении'),
        ('approved', 'Одобрена'),
        ('rejected', 'Отклонена'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='adoption_applications',
        verbose_name='Пользователь',
    )
    pet = models.ForeignKey(Pet, on_delete=models.CASCADE, verbose_name='Питомец')
    full_name = models.CharField(
        'ФИО кандидата',
        max_length=150,
        validators=[MinLengthValidator(3, message='Укажите полное имя (не менее 3 символов).')],
    )
    phone = models.CharField('Телефон', max_length=30, validators=[phone_validator])
    email = models.EmailField('E-mail')
    housing_conditions = models.CharField(
        'Условия проживания',
        max_length=200,
        validators=[MinLengthValidator(5, message='Опишите условия проживания (не менее 5 символов).')],
        help_text='Квартира/дом, своё или съёмное жильё',
    )
    experience = models.TextField(
        'Опыт содержания животных и почему хотите забрать',
        validators=[MinLengthValidator(10, message='Расскажите подробнее (не менее 10 символов).')],
    )
    status = models.CharField('Статус модерации', max_length=20, choices=STATUS_CHOICES, default='new')
    admin_note = models.TextField('Заметка администратора', blank=True)
    created_at = models.DateTimeField('Дата подачи', auto_now_add=True)

    class Meta:
        verbose_name = 'Анкета на усыновление'
        verbose_name_plural = 'Анкеты на усыновление'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.full_name} → {self.pet.name} ({self.get_status_display()})'


class Donation(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='donations',
        verbose_name='Пользователь',
    )
    donor_name = models.CharField('Имя благотворителя', max_length=120, default='Аноним')
    email = models.EmailField('E-mail', blank=True)
    amount = models.DecimalField(
        'Сумма (₽)',
        max_digits=10,
        decimal_places=2,
        validators=[
            MinValueValidator(Decimal('1.00'), message='Сумма пожертвования должна быть не менее 1 ₽.'),
            MaxValueValidator(Decimal('10000000.00'), message='Слишком большая сумма пожертвования.'),
        ],
    )
    comment = models.CharField('Комментарий / Назначение', max_length=255, blank=True)
    is_confirmed = models.BooleanField('Платёж подтверждён', default=True)
    created_at = models.DateTimeField('Дата поступления', auto_now_add=True)

    class Meta:
        verbose_name = 'Пожертвование'
        verbose_name_plural = 'Пожертвования'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.donor_name}: +{self.amount} ₽'


class Expense(models.Model):
    CATEGORY_CHOICES = [
        ('food', 'Корм и наполнители'),
        ('vet', 'Ветеринария и лекарства'),
        ('shelter', 'Содержание приюта'),
        ('other', 'Прочее'),
    ]

    title = models.CharField('Статья расхода', max_length=150)
    category = models.CharField('Категория', max_length=20, choices=CATEGORY_CHOICES)
    amount = models.DecimalField(
        'Сумма (₽)',
        max_digits=10,
        decimal_places=2,
        validators=[
            MinValueValidator(Decimal('1.00'), message='Сумма расхода должна быть больше нуля.'),
        ],
    )
    description = models.TextField('Комментарий', blank=True)
    spent_at = models.DateField('Дата расхода')

    class Meta:
        verbose_name = 'Расход'
        verbose_name_plural = 'Расходы'
        ordering = ['-spent_at']

    def __str__(self):
        return f'{self.title}: -{self.amount} ₽'


class BlogPost(models.Model):
    title = models.CharField('Заголовок', max_length=200)
    slug = models.SlugField('URL-метка', unique=True)
    content = models.TextField(
        'Текст статьи',
        validators=[MinLengthValidator(20, message='Текст статьи должен содержать не менее 20 символов.')],
    )
    cover = models.ImageField('Обложка', upload_to='blog/', blank=True, null=True)
    created_at = models.DateTimeField('Дата публикации', auto_now_add=True)
    is_published = models.BooleanField('Опубликовано', default=True)

    class Meta:
        verbose_name = 'Статья блога'
        verbose_name_plural = 'Блог'
        ordering = ['-created_at']

    def __str__(self):
        return self.title
