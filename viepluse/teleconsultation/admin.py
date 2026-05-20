from django.contrib import admin
from .models import Consultation

@admin.register(Consultation)
class ConsultationAdmin(admin.ModelAdmin):
    list_display = ('date_heure', 'patient', 'medecin', 'statut')
    list_filter = ('statut', 'date_heure')
    search_fields = ('patient__last_name', 'medecin__last_name', 'motif')
    readonly_fields = ('code_session', 'date_creation')
