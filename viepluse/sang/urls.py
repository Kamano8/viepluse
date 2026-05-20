from django.urls import path
from . import views

urlpatterns = [
    path('', views.vue_carte_sang, name='sang_carte'),
    path('donner/', views.vue_inscription_donneur, name='sang_donner'),
    path('gestion/', views.vue_gestion_stock, name='sang_gestion'),
    path('gestion/modifier/', views.vue_modifier_stock_sang,
         name='sang_modifier_stock'),
    path('gestion/urgence/', views.vue_urgence_sang,
         name='sang_urgence'),
    path('gestion/don/', views.vue_enregistrer_don,
         name='sang_enregistrer_don'),
]