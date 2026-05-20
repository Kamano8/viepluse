from django.urls import path
from . import views

urlpatterns = [
    path('', views.vue_dashboard_medecin, name='medecin_dashboard'),
    path('patients/', views.vue_liste_patients, name='medecin_patients'),
    path('patient/<int:patient_id>/', views.vue_dossier_patient,
         name='medecin_dossier_patient'),
    path('consultation/new/', views.vue_nouvelle_consultation,
         name='medecin_nouvelle_consultation'),
    path('ordonnances/', views.vue_ordonnances,
         name='medecin_ordonnances'),
    path('ordonnances/new/', views.vue_nouvelle_ordonnance,
         name='medecin_nouvelle_ordonnance'),
    path('planning/', views.vue_planning,
         name='medecin_planning'),
]