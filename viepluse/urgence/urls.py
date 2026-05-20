from django.urls import path
from . import views

urlpatterns = [
    path('centrale/', views.vue_centrale, name='urgence_centrale'),
    path('appel/new/', views.vue_nouvel_appel, name='urgence_nouvel_appel'),
    path('dispatch/', views.vue_dispatch, name='urgence_dispatch'),
    path('historique/', views.vue_historique, name='urgence_historique'),
    path('stats/', views.vue_statistiques, name='urgence_stats'),
    path('api/live/', views.api_appels_live, name='urgence_api_live'),
]