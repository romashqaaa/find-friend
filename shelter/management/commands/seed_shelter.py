from datetime import date
from decimal import Decimal
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from shelter.models import AdoptionApplication, BlogPost, Donation, Expense, Pet, RescueStory


class Command(BaseCommand):
    help = 'Заполняет базу тестовыми пользователями, питомцами, заявками, финансами и статьями'

    def handle(self, *args, **options):
        admin_user, _ = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@findfriend.ru',
                'first_name': 'Администратор',
                'last_name': 'Приюта',
                'is_staff': True,
                'is_superuser': True,
            },
        )
        admin_user.set_password('admin123')
        admin_user.save()

        elena, _ = User.objects.get_or_create(
            username='elena',
            defaults={
                'email': 'elena@example.com',
                'first_name': 'Елена',
                'last_name': 'Соколова',
            },
        )
        elena.set_password('User12345!')
        elena.save()

        ivan, _ = User.objects.get_or_create(
            username='ivan',
            defaults={
                'email': 'ivan@example.com',
                'first_name': 'Иван',
                'last_name': 'Морозов',
            },
        )
        ivan.set_password('User12345!')
        ivan.save()

        if Pet.objects.exists():
            self.stdout.write(self.style.WARNING('Питомцы уже существуют. Пользователи обновлены.'))
            return

        rex = Pet.objects.create(
            name='Рекс',
            species='dog',
            age='2 года',
            character='Уравновешенный, контактный, знает базовые команды',
            description=(
                'Рекс привит, чипирован и обработан от паразитов. Отлично ходит на поводке, '
                'спокойно реагирует на городскую среду и обожает длительные прогулки в парке.'
            ),
            status='looking',
        )
        murka = Pet.objects.create(
            name='Мурка',
            species='cat',
            age='1 год 4 месяца',
            character='Тихая, деликатная, приучена к лотку и когтеточке',
            description=(
                'Стерилизована и полностью привита. Любит наблюдать за окном и проводить вечера рядом с человеком. '
                'Подойдёт для спокойной квартиры.'
            ),
            status='looking',
        )
        nord = Pet.objects.create(
            name='Норд',
            species='dog',
            age='11 месяцев',
            character='Любознательный, энергичный, легко обучается',
            description=(
                'Молодой пёс с мягким характером. Прекрасно ладит с другими собаками, '
                'ищет активную семью, готовую уделять время прогулкам и играм.'
            ),
            status='looking',
        )
        barsik = Pet.objects.create(
            name='Барсик',
            species='cat',
            age='8 месяцев',
            character='Доверчивый, игривый, мурчит при встрече',
            description=(
                'Сейчас проходит финальный курс восстановления после травмы лапы под наблюдением ветеринара. '
                'Через несколько недель будет готов к переезду.'
            ),
            status='treatment',
        )
        luna = Pet.objects.create(
            name='Луна',
            species='dog',
            age='3 года',
            character='Нежная, преданная, чуткая',
            description='Нашла свою любящую семью этой осенью и уже освоилась на новом месте.',
            status='adopted',
        )

        # Тестовые заявки на усыновление в БД
        AdoptionApplication.objects.create(
            user=elena,
            pet=murka,
            full_name='Соколова Елена Викторовна',
            phone='+7 (914) 555-12-34',
            email='elena@example.com',
            housing_conditions='Собственная 2-комнатная квартира, сетки-антикошка на окнах',
            experience='Ранее 12 лет жила кошка, работаю удалённо, готова уделять много внимания.',
            status='new',
        )
        AdoptionApplication.objects.create(
            user=ivan,
            pet=rex,
            full_name='Морозов Иван Алексеевич',
            phone='+7 (924) 321-09-87',
            email='ivan@example.com',
            housing_conditions='Частный дом с огороженным участком',
            experience='Есть опыт воспитания крупных собак, рядом лес для ежедневных прогулок.',
            status='review',
            admin_note='Созвонились, договорились о знакомстве в приюте на субботу.',
        )
        AdoptionApplication.objects.create(
            user=elena,
            pet=luna,
            full_name='Соколова Елена Викторовна',
            phone='+7 (914) 555-12-34',
            email='elena@example.com',
            housing_conditions='Собственная квартира',
            experience='Успешно прошла собеседование с куратором и забрала Луну домой.',
            status='approved',
            admin_note='Договор подписан, Луна дома.',
        )

        RescueStory.objects.create(
            title='Как Луна перестала бояться людей и нашла семью',
            pet=luna,
            summary=(
                'Луну заметили зимой на окраине города — она пряталась под бетонной плитой и не подходила к прохожим. '
                'Две недели волонтёры приезжали кормить её в одно и то же время, пока она не доверилась. '
                'После обследования и месяца социализации Луна уехала в дом, где её давно ждали.'
            ),
            date_rescued=date(2026, 2, 14),
        )
        RescueStory.objects.create(
            title='Вторая жизнь для Рекса после промзоны',
            pet=rex,
            summary=(
                'Рекса привезли с обморожением и сильным истощением. Врачи боролись за его восстановление три недели. '
                'Сегодня это крепкий, весёлый пёс, который встречает каждого гостя вилянием хвоста.'
            ),
            date_rescued=date(2026, 5, 20),
        )
        RescueStory.objects.create(
            title='Мурка из расселённого дома',
            pet=murka,
            summary=(
                'Когда старый дом готовили к сносу, соседи сообщили о кошке, оставшейся в пустом подъезде. '
                'Мы забрали Мурку в тот же вечер — теперь она в тепле и ждёт своего человека.'
            ),
            date_rescued=date(2026, 8, 9),
        )

        Donation.objects.create(
            user=elena,
            donor_name='Елена Соколова',
            email='elena@example.com',
            amount=Decimal('2500.00'),
            comment='На корм для подопечных',
        )
        Donation.objects.create(
            donor_name='Аноним',
            amount=Decimal('5000.00'),
            comment='На лечение Барсика',
        )
        Donation.objects.create(
            user=ivan,
            donor_name='Иван Морозов',
            email='ivan@example.com',
            amount=Decimal('1500.00'),
            comment='Ежемесячная помощь приюту',
        )

        Expense.objects.create(
            title='Закупка сухого корма (30 кг)',
            category='food',
            amount=Decimal('3200.00'),
            description='Гипоаллергенный корм для собак и кошек',
            spent_at=date(2026, 11, 10),
        )
        Expense.objects.create(
            title='Осмотр ветеринара и вакцинация',
            category='vet',
            amount=Decimal('1800.00'),
            description='Плановые прививки и анализы для новых подопечных',
            spent_at=date(2026, 11, 18),
        )

        BlogPost.objects.create(
            title='Первые семь дней дома: как помочь питомцу адаптироваться',
            slug='pervye-sem-dney-doma',
            content=(
                'Переезд из приюта — большое событие для животного, даже если в новом доме тихо и тепло.\n\n'
                'Заранее подготовьте спокойный угол, где питомца никто не будет тревожить, поставьте миски и лоток '
                'на постоянные места. В первые дни не зовите гостей и не настаивайте на тесном контакте — '
                'дайте новому другу изучить пространство в собственном темпе.\n\n'
                'Предсказуемый режим кормления и прогулок помогает снизить тревожность быстрее любых игрушек.'
            ),
        )
        BlogPost.objects.create(
            title='Как поддержать приют, если пока нельзя завести животное',
            slug='kak-podderzhat-priyut',
            content=(
                'Помощь приюту — это не только финансовые переводы. Каждую неделю нам нужны автоволонтёры для поездок '
                'в ветеринарную клинику, руки для выгула собак и фотографы, помогающие делать живые портреты для анкет.\n\n'
                'Даже один репост карточки подопечного или упаковка впитывающих пелёнок реально приближают день, '
                'когда животное найдёт дом.'
            ),
        )

        self.stdout.write(self.style.SUCCESS(
            'Тестовые данные созданы! Логины: admin / admin123 (админ), elena / User12345!, ivan / User12345!'
        ))
