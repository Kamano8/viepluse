from django.db import models
from django.utils import timezone


class Consultation(models.Model):
    """
    Consultation médicale complète
    """
    TYPES = [
        ('CABINET', 'Consultation cabinet'),
        ('URGENCE', 'Urgence'),
        ('TELECONSULTATION', 'Téléconsultation'),
        ('DOMICILE', 'Visite à domicile'),
        ('SUIVI', 'Consultation de suivi'),
    ]

    patient = models.ForeignKey(
        'patient.Patient',
        on_delete=models.CASCADE,
        related_name='consultations',
        verbose_name='Patient'
    )
    medecin = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.CASCADE,
        related_name='consultations_medecin',
        verbose_name='Médecin'
    )
    hopital = models.ForeignKey(
        'hopital.Hopital',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        verbose_name='Hôpital'
    )
    type_consultation = models.CharField(
        max_length=20,
        choices=TYPES,
        default='CABINET',
        verbose_name='Type'
    )
    date = models.DateTimeField(
        default=timezone.now,
        verbose_name='Date et heure'
    )
    motif = models.TextField(verbose_name='Motif de consultation')
    anamnese = models.TextField(
        blank=True,
        verbose_name='Anamnèse (historique)'
    )
    examen_clinique = models.TextField(
        blank=True,
        verbose_name='Examen clinique'
    )
    diagnostic = models.TextField(
        blank=True,
        verbose_name='Diagnostic'
    )
    traitement = models.TextField(
        blank=True,
        verbose_name='Traitement prescrit'
    )
    notes = models.TextField(
        blank=True,
        verbose_name='Notes supplémentaires'
    )
    fichier = models.FileField(
        upload_to='consultations/',
        blank=True, null=True,
        verbose_name='Fichier joint'
    )
    prochain_rdv = models.DateField(
        null=True, blank=True,
        verbose_name='Prochain rendez-vous'
    )
    est_confidentielle = models.BooleanField(
        default=False,
        verbose_name='Confidentielle'
    )
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date']
        verbose_name = 'Consultation'

    def __str__(self):
        return (
            f"Consultation {self.patient.nom_complet} "
            f"— Dr.{self.medecin.last_name} "
            f"— {self.date.strftime('%d/%m/%Y')}"
        )


class Ordonnance(models.Model):
    """
    Ordonnance médicale électronique
    """
    STATUTS = [
        ('ACTIVE', 'Active'),
        ('UTILISEE', 'Utilisée'),
        ('EXPIREE', 'Expirée'),
        ('ANNULEE', 'Annulée'),
    ]

    consultation = models.OneToOneField(
        Consultation,
        on_delete=models.CASCADE,
        related_name='ordonnance',
        null=True, blank=True
    )
    medecin = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.CASCADE,
        related_name='ordonnances_medecin'
    )
    patient = models.ForeignKey(
        'patient.Patient',
        on_delete=models.CASCADE,
        related_name='ordonnances'
    )
    medicaments = models.TextField(
        verbose_name='Médicaments prescrits'
    )
    instructions = models.TextField(
        blank=True,
        verbose_name='Instructions au patient'
    )
    date_emission = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Date d\'émission'
    )
    date_expiration = models.DateField(
        verbose_name='Date d\'expiration'
    )
    statut = models.CharField(
        max_length=20,
        choices=STATUTS,
        default='ACTIVE'
    )
    numero = models.CharField(
        max_length=20,
        unique=True,
        blank=True
    )

    class Meta:
        ordering = ['-date_emission']
        verbose_name = 'Ordonnance'

    def save(self, *args, **kwargs):
        # Générer numéro ordonnance automatiquement
        if not self.numero:
            import uuid
            self.numero = f"ORD-{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Ordonnance {self.numero} — {self.patient.nom_complet}"

    @property
    def est_expiree(self):
        from datetime import date
        return date.today() > self.date_expiration


class PlanningMedecin(models.Model):
    """
    Planning hebdomadaire du médecin
    """
    JOURS = [
        (0, 'Lundi'), (1, 'Mardi'), (2, 'Mercredi'),
        (3, 'Jeudi'), (4, 'Vendredi'), (5, 'Samedi'),
    ]

    medecin = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.CASCADE,
        related_name='planning'
    )
    jour = models.IntegerField(choices=JOURS)
    heure_debut = models.TimeField()
    heure_fin = models.TimeField()
    hopital = models.ForeignKey(
        'hopital.Hopital',
        on_delete=models.SET_NULL,
        null=True
    )
    disponible = models.BooleanField(default=True)

    class Meta:
        unique_together = ['medecin', 'jour']
        ordering = ['jour', 'heure_debut']
        verbose_name = 'Planning Médecin'


class RendezVous(models.Model):
    """
    Rendez-vous médecin-patient
    """
    STATUTS = [
        ('CONFIRME', 'Confirmé'),
        ('EN_ATTENTE', 'En attente'),
        ('ANNULE', 'Annulé'),
        ('TERMINE', 'Terminé'),
        ('ABSENT', 'Patient absent'),
    ]

    patient = models.ForeignKey(
        'patient.Patient',
        on_delete=models.CASCADE,
        related_name='rendez_vous'
    )
    medecin = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.CASCADE,
        related_name='rendez_vous'
    )
    hopital = models.ForeignKey(
        'hopital.Hopital',
        on_delete=models.SET_NULL,
        null=True
    )
    date_rdv = models.DateTimeField(verbose_name='Date RDV')
    motif = models.TextField(verbose_name='Motif')
    statut = models.CharField(
        max_length=20,
        choices=STATUTS,
        default='EN_ATTENTE'
    )
    notes = models.TextField(blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['date_rdv']
        verbose_name = 'Rendez-vous'

    def __str__(self):
        return (
            f"RDV {self.patient.nom_complet} "
            f"— Dr.{self.medecin.last_name} "
            f"— {self.date_rdv.strftime('%d/%m/%Y %H:%M')}"
        )