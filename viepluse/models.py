from django.db import models
from viepluse.accounts.models import CustomUser
from viepluse.patient.models import Patient
from viepluse.hopital.models import Hopital

class Analyse(models.Model):
    STATUTS = [
        ('EN_ATTENTE', 'En attente'),
        ('PRELEVEMENT_FAIT', 'Prélèvement effectué'),
        ('EN_COURS', 'Analyse en cours'),
        ('TERMINE', 'Terminé'),
        ('ANNULE', 'Annulé'),
    ]
    PRIORITES = [('NORMALE', 'Normale'), ('URGENTE', 'Urgente')]

    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='analyses')
    hopital = models.ForeignKey(Hopital, on_delete=models.CASCADE)
    prescripteur = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, related_name='analyses_prescrites')
    type_analyse = models.CharField(max_length=100) # ex: NFS, Glycémie, Groupe Sanguin
    description = models.TextField(blank=True, help_text="Notes cliniques ou motifs de l'examen")
    priorite = models.CharField(max_length=10, choices=PRIORITES, default='NORMALE')
    statut = models.CharField(max_length=20, choices=STATUTS, default='EN_ATTENTE')
    date_demande = models.DateTimeField(auto_now_add=True)
    date_cloture = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Analyse"
        ordering = ['-date_demande']

    def __str__(self):
        return f"{self.type_analyse} - {self.patient.nom_complet}"

class ResultatAnalyse(models.Model):
    analyse = models.OneToOneField(Analyse, on_delete=models.CASCADE, related_name='resultat')
    laborantin = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, limit_choices_to={'role': 'LABORANTIN'})
    valeurs = models.JSONField(default=dict, help_text="Format: {'Paramètre': 'Valeur'}")
    conclusion = models.TextField()
    date_resultat = models.DateTimeField(auto_now_add=True)
    document_pdf = models.FileField(upload_to='laboratoire/resultats/', null=True, blank=True)

    class Meta:
        verbose_name = "Résultat d'analyse"
        verbose_name_plural = "Résultats d'analyses"

    def __str__(self):
        return f"Résultat: {self.analyse.type_analyse} ({self.analyse.patient.nom_complet})"