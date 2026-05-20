from django.urls import path

urlpatterns = [
    # Route temporaire pour éviter l'erreur 404/ImportError
    path('', lambda r: None, name='ambulancier_dashboard'), 
]