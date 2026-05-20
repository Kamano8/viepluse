from django.contrib import admin
from .models import Analyse

@admin.register(Analyse)
class AnalyseAdmin(admin.ModelAdmin):
    list_display = ('nom', 'nombre')
    search_fields = ('nom',)
