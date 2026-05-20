from django.urls import path
from . import views

urlpatterns = [
    path('', views.vue_espace_patient, name='patient_accueil'),
    path('dossier/', views.vue_mon_dossier, name='patient_dossier'),
    path('consultations/', views.vue_mes_consultations,
         name='patient_consultations'),
    path('ordonnances/', views.vue_mes_ordonnances,
         name='patient_ordonnances'),
    path('rdv/', views.vue_prendre_rdv, name='patient_rdv'),
    path('creer/', views.vue_creer_dossier,
         name='patient_creer_dossier'),
]