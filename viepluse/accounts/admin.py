from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, Notification


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    """
    Administration des utilisateurs ViePlus
    """
    list_display = [
        'username', 'get_full_name', 'email',
        'role', 'hopital', 'is_verified', 'is_active'
    ]
    list_filter = ['role', 'is_verified', 'is_active']
    search_fields = ['username', 'email', 'first_name', 'last_name']

    fieldsets = UserAdmin.fieldsets + (
        ('Informations ViePlus', {
            'fields': ('role', 'hopital', 'telephone', 'photo', 'is_verified')
        }),
    )


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['titre', 'destinataire', 'type', 'lue', 'date_creation']
    list_filter = ['type', 'lue']
    search_fields = ['titre', 'message']