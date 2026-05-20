from django.urls import path
from . import views

urlpatterns = [
    path('', views.vue_inventaire, name='pharmacie_inventaire'),
    path('ajouter/', views.vue_ajouter_stock,
         name='pharmacie_ajouter_stock'),
    path('stock/<int:stock_id>/modifier/', views.vue_modifier_stock,
         name='pharmacie_modifier_stock'),
    path('commandes/', views.vue_commandes,
         name='pharmacie_commandes'),
    path('commandes/creer/', views.vue_creer_commande,
         name='pharmacie_creer_commande'),
    path('commandes/<int:commande_id>/reception/',
         views.vue_reception_commande,
         name='pharmacie_reception'),
]