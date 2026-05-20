from django.db import models
from django.utils import timezone


class AppelUrgence(models.Model):
    """
    Appel d'urgence entrant dans la centrale ViePlus
    """
    NIVEAUX_TRIAGE = [
        ('P1', 'P1 — Critique (vie en danger)'),
        ('P2', 'P2 — Urgent'),
        ('P3', 'P3 — Non urgent'),
    ]
    TYPES_URGENCE = [
        ('ACCIDENT', 'Accident de la route'),
        ('CARDIAQUE', 'Problème cardiaque'),
        ('ACCOUCHEMENT', 'Accouchement'),
        ('TRAUMA', 'Traumatisme'),
        ('INTOXICATION', 'Intoxication'),
        ('RESPIRATOIRE', 'Détresse respiratoire'),
        ('NEUROLOGIQUE', 'Problème neurologique'),
        ('AUTRE', 'Autre'),
    ]
    STATUTS = [
        ('RECU', 'Reçu — En attente'),
        ('DISPATCHE', 'Dispatché'),
        ('EN_COURS', 'En cours'),
        ('TERMINE', 'Terminé'),
        ('ANNULE', 'Annulé'),
    ]

    # Appelant
    appelant_nom = models.CharField(
        max_length=100, blank=True,
        verbose_name='Nom appelant'
    )
    telephone = models.CharField(
        max_length=20,
        verbose_name='Téléphone'
    )

    # Localisation
    localisation_texte = models.TextField(
        verbose_name='Localisation décrite'
    )
    gps_lat = models.DecimalField(
        max_digits=9, decimal_places=6,
        null=True, blank=True
    )
    gps_lng = models.DecimalField(
        max_digits=9, decimal_places=6,
        null=True, blank=True
    )

    # Urgence
    type_urgence = models.CharField(
        max_length=20,
        choices=TYPES_URGENCE,
        default='AUTRE'
    )
    description = models.TextField(blank=True)
    niveau_triage = models.CharField(
        max_length=2,
        choices=NIVEAUX_TRIAGE,
        default='P2'
    )

    # Dispatch
    statut = models.CharField(
        max_length=20,
        choices=STATUTS,
        default='RECU'
    )
    ambulance_assignee = models.ForeignKey(
        'ambulancier.Ambulance',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='missions',
        verbose_name='Ambulance assignée'
    )
    hopital_destination = models.ForeignKey(
        'hopital.Hopital',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        verbose_name='Hôpital destination'
    )
    operateur = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        verbose_name='Opérateur centrale'
    )

    # Timestamps
    date_appel = models.DateTimeField(
        default=timezone.now,
        verbose_name='Date appel'
    )
    date_dispatch = models.DateTimeField(null=True, blank=True)
    date_cloture = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-date_appel']
        verbose_name = 'Appel Urgence'

    def __str__(self):
        return (
            f"[{self.niveau_triage}] {self.get_type_urgence_display()} "
            f"— {self.telephone} "
            f"— {self.date_appel.strftime('%d/%m %H:%M')}"
        )

    @property
    def duree_attente(self):
        """Durée depuis l'appel en minutes"""
        delta = timezone.now() - self.date_appel
        return int(delta.total_seconds() / 60)

    @property
    def couleur_triage(self):
        couleurs = {
            'P1': 'rouge-urgence',
            'P2': 'orange-alerte',
            'P3': 'vert-sante'
        }
        return couleurs.get(self.niveau_triage, 'gris-texte')