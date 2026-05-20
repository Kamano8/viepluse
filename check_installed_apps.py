import os
import django

# Initialiser Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'viepluse.settings')
django.setup()

from django.apps import apps

# Vérifier si l'application teleconsultation est installée
if apps.is_installed('viepluse.teleconsultation'):
    print("L'application 'viepluse.teleconsultation' est installée et reconnue.")
else:
    print("L'application 'viepluse.teleconsultation' n'est pas reconnue. Vérifiez la configuration.")