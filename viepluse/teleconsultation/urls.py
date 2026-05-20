from django.urls import path
from . import views

urlpatterns = [
    path('rdv/', views.rdv, name='teleconsultation_rdv'),
    path('rdv/<uuid:code_session>/', views.detail_rdv, name='teleconsultation_detail'),
    path('rdv/<uuid:code_session>/appel/', views.rejoindre_appel, name='teleconsultation_appel'),
]
