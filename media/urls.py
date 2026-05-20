from django.urls import path
from . import views

urlpatterns = [
    path('', views.vue_dashboard, name='hopital_dashboard'),
    path('lits/', views.vue_lits, name='hopital_lits'),
    path('transferts/', views.vue_transferts, name='hopital_transferts'),
    path('rapports/', views.vue_rapports, name='hopital_rapports'),
    path('parametres/', views.vue_parametres, name='hopital_parametres'),
]