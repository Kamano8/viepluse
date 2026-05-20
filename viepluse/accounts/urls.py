from django.urls import path
from . import views

urlpatterns = [
    path('connexion/', views.vue_connexion, name='connexion'),
    path('deconnexion/', views.vue_deconnexion, name='deconnexion'),
    path('inscription/', views.vue_inscription, name='inscription'),
    path('profil/', views.vue_profil, name='profil'),
    path('notifications/', views.vue_notifications, name='notifications'),
    path('redirect/', views.vue_redirect, name='auth_redirect'),
    path('reinitialisation-mot-de-passe/', views.vue_reinitialisation_mot_de_passe, name='reinitialisation_mot_de_passe'),
]