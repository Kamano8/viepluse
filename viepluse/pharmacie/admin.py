from django.contrib import admin
from .models import Medicament, StockMedicament, CommandeMedicament, MouvementStock

admin.site.register(Medicament)
admin.site.register(StockMedicament)
admin.site.register(CommandeMedicament)
admin.site.register(MouvementStock)