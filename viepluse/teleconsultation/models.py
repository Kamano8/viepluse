from django.db import models
from django.conf import settings
import uuid

class Consultation(models.Model):
    STATUTS = [
        ('PLANIFIEE', 'Planifiée'),
        ('EN_COURS', 'En cours'),
        ('TERMINEE', 'Terminée'),
        ('ANNULEE', 'Annulée'),
    ]

    # Référence à CustomUser pour le patient et le médecin
    patient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='consultations_patients',
        limit_choices_to={'role': 'PATIENT'}
    )
    medecin = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='consultations_medecins',
        limit_choices_to={'role': 'MEDECIN'}
    )
    
    date_heure = models.DateTimeField(verbose_name="Date et heure du RDV")
    motif = models.TextField(verbose_name="Motif de la consultation")
    compte_rendu = models.TextField(blank=True, null=True, verbose_name="Compte-rendu médical")
    ordonnance_texte = models.TextField(blank=True, null=True, verbose_name="Notes d'ordonnance")
    
    statut = models.CharField(max_length=20, choices=STATUTS, default='PLANIFIEE')
    code_session = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date_heure']

    def __str__(self):
        return f"RDV {self.date_heure.strftime('%d/%m/%Y %H:%M')} | {self.patient.get_full_name()}"
