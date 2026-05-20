from django.contrib import admin
from django.urls import path, include
from django.conf.urls.static import static
from django.conf import settings

urlpatterns = [
    # Admin Django
    path('django-admin/', admin.site.urls),

    # Portail public à la racine
    path('', include('viepluse.portail_public.urls')),

    # Authentification
    path('auth/', include('viepluse.accounts.urls')),
    # Espaces selon rôles
    path('hopital/', include('viepluse.hopital.urls')),
    path('urgence/', include('viepluse.urgence.urls')),
    path('patient/', include('viepluse.patient.urls')),
    path('medecin/', include('viepluse.medecin.urls')),
    path('admin-panel/', include('viepluse.administration.urls')),
    path('labo/', include('viepluse.laboratoire.urls')),
    path('teleconsultation/', include('viepluse.teleconsultation.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

