from django.contrib import admin
from django.db.models import Sum
from django.utils.html import format_html
from .models import AdoptionApplication, BlogPost, Donation, Expense, Pet, RescueStory

admin.site.site_header = 'Приют «Найди друга» — Администрирование'
admin.site.site_title = 'Найди друга'


@admin.register(Pet)
class PetAdmin(admin.ModelAdmin):
    list_display = ('preview', 'name', 'species', 'age', 'status', 'created_at')
    list_filter = ('species', 'status')
    list_editable = ('status',)
    search_fields = ('name', 'character', 'description')

    @admin.display(description='Фото')
    def preview(self, obj):
        if obj.photo:
            return format_html(
                '<img src="{}" style="width:48px;height:48px;object-fit:cover;border-radius:4px;">',
                obj.photo.url
            )
        return '—'


@admin.register(AdoptionApplication)
class AdoptionApplicationAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'user', 'pet', 'phone', 'email', 'status', 'created_at')
    list_filter = ('status', 'pet__species')
    search_fields = ('full_name', 'phone', 'email', 'pet__name')
    actions = ['approve_and_adopt', 'reject_applications']

    @admin.action(description='Одобрить анкету и перевести питомца в статус «Усыновлён»')
    def approve_and_adopt(self, request, queryset):
        for app in queryset:
            app.status = 'approved'
            app.save()
            app.pet.status = 'adopted'
            app.pet.save()

    @admin.action(description='Отклонить выбранные анкеты')
    def reject_applications(self, request, queryset):
        queryset.update(status='rejected')


class FinanceSummaryMixin:
    def changelist_view(self, request, extra_context=None):
        extra_context = extra_context or {}
        total_in = Donation.objects.filter(is_confirmed=True).aggregate(s=Sum('amount'))['s'] or 0
        total_out = Expense.objects.aggregate(s=Sum('amount'))['s'] or 0
        balance = total_in - total_out
        extra_context['title'] = (
            f'{self.model._meta.verbose_name_plural} | '
            f'Собрано: {total_in:.2f} ₽ | Потрачено: {total_out:.2f} ₽ | Баланс: {balance:.2f} ₽'
        )
        return super().changelist_view(request, extra_context=extra_context)


@admin.register(Donation)
class DonationAdmin(FinanceSummaryMixin, admin.ModelAdmin):
    list_display = ('donor_name', 'user', 'amount', 'comment', 'is_confirmed', 'created_at')
    list_filter = ('is_confirmed', 'created_at')
    search_fields = ('donor_name', 'email', 'comment')


@admin.register(Expense)
class ExpenseAdmin(FinanceSummaryMixin, admin.ModelAdmin):
    list_display = ('title', 'category', 'amount', 'spent_at')
    list_filter = ('category', 'spent_at')
    search_fields = ('title', 'description')


@admin.register(RescueStory)
class RescueStoryAdmin(admin.ModelAdmin):
    list_display = ('title', 'pet', 'date_rescued', 'is_published')
    list_filter = ('is_published',)


@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = ('title', 'created_at', 'is_published')
    list_filter = ('is_published',)
    prepopulated_fields = {'slug': ('title',)}
