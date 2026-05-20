from django.urls import path
from . import views

urlpatterns = [
    path('', views.vue_accueil, name='accueil'),
    path('carte/', views.vue_carte_hopitaux, name='carte_hopitaux'),
    path('urgence/', views.vue_urgence_publique, name='urgence_publique'),
    path('sang/', views.vue_dons_sang, name='dons_sang'),
    path('actualites/', views.vue_actualites, name='actualites'),
    path('mission/', views.vue_mission, name='mission'),
    path('contact/', views.vue_contact, name='contact'),
]