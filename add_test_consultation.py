import os
import sys  # Ajout pour inclure le chemin du projet
import django
from django.contrib.auth import get_user_model
from django.utils.timezone import now

# Ajouter le chemin du projet au PYTHONPATH
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'viepluse.settings')
django.setup()

from teleconsultation.models import Consultation  # Import après la configuration

# Récupérer le modèle User
User = get_user_model()

# Créer un utilisateur médecin de test
medecin, created = User.objects.get_or_create(
    username='test_medecin',
    defaults={
        'first_name': 'Test',
        'last_name': 'Médecin',
        'email': 'test_medecin@example.com',
        'role': 'MEDECIN'
    }
)

# Créer un utilisateur patient de test
patient, created = User.objects.get_or_create(
    username='test_patient',
    defaults={
        'first_name': 'Test',
        'last_name': 'Patient',
        'email': 'test_patient@example.com',
        'role': 'PATIENT'
    }
)

# Ajouter une consultation de test
consultation = Consultation.objects.create(
    medecin=medecin,
    patient=patient,
    date_heure=now(),
    statut='PLANIFIEE',
)

print("Consultation de test ajoutée avec succès :", consultation)