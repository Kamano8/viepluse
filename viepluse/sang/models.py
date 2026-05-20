from django.db import models


class StockSang(models.Model):
    GROUPES = [
        ('A+', 'A+'), ('A-', 'A-'),
        ('B+', 'B+'), ('B-', 'B-'),
        ('AB+', 'AB+'), ('AB-', 'AB-'),
        ('O+', 'O+'), ('O-', 'O-'),
    ]

    hopital = models.ForeignKey(
        'hopital.Hopital', on_delete=models.CASCADE,
        related_name='stocks_sang'
    )
    groupe_sanguin = models.CharField(max_length=3, choices=GROUPES)
    quantite_poches = models.IntegerField(default=0)
    seuil_critique = models.IntegerField(default=5)
    date_mise_a_jour = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['hopital', 'groupe_sanguin']
        verbose_name = 'Stock Sang'

    def __str__(self):
        return (
            f"{self.groupe_sanguin} — "
            f"{self.quantite_poches} poches — "
            f"{self.hopital.nom}"
        )

    @property
    def est_critique(self):
        return self.quantite_poches <= self.seuil_critique

    @property
    def statut(self):
        if self.quantite_poches == 0:
            return 'vide'
        if self.est_critique:
            return 'critique'
        if self.quantite_poches <= self.seuil_critique * 2:
            return 'bas'
        return 'ok'


class DonneurSang(models.Model):
    nom = models.CharField(max_length=100)
    telephone = models.CharField(max_length=20)
    groupe_sanguin = models.CharField(max_length=3)
    ville = models.CharField(max_length=100, default='Conakry')
    derniere_donation = models.DateField(null=True, blank=True)
    eligible = models.BooleanField(default=True)
    hopital_inscription = models.ForeignKey(
        'hopital.Hopital', on_delete=models.SET_NULL,
        null=True, blank=True
    )
    date_inscription = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date_inscription']
        verbose_name = 'Donneur de Sang'

    def __str__(self):
        return f"{self.nom} — {self.groupe_sanguin}"

    @property
    def peut_donner(self):
        if not self.eligible:
            return False
        if not self.derniere_donation:
            return True
        from datetime import date
        from dateutil.relativedelta import relativedelta
        return date.today() >= (
            self.derniere_donation +
            relativedelta(months=3)
        )


class DonSang(models.Model):
    STATUTS = [
        ('VALIDE', 'Valide'),
        ('REFUSE', 'Refusé'),
        ('EN_ATTENTE', 'En attente analyse'),
    ]

    donneur = models.ForeignKey(
        DonneurSang, on_delete=models.CASCADE,
        related_name='dons'
    )
    hopital = models.ForeignKey(
        'hopital.Hopital', on_delete=models.CASCADE
    )
    groupe_sanguin = models.CharField(max_length=3)
    volume_ml = models.IntegerField(default=450)
    statut = models.CharField(
        max_length=20, choices=STATUTS,
        default='EN_ATTENTE'
    )
    date_don = models.DateTimeField(auto_now_add=True)
    collecte_par = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.SET_NULL, null=True
    )
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['-date_don']
        verbose_name = 'Don de Sang'


class DemandeUrgenceSang(models.Model):
    """
    Appel d'urgence pour un groupe sanguin rare
    """
    hopital = models.ForeignKey(
        'hopital.Hopital', on_delete=models.CASCADE
    )
    groupe_sanguin = models.CharField(max_length=3)
    quantite_poches_requises = models.IntegerField(default=1)
    motif = models.TextField()
    statut = models.CharField(
        max_length=20,
        default='ACTIVE',
        choices=[('ACTIVE', 'Active'), ('RESOLUE', 'Résolue')]
    )
    date_demande = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date_demande']
        verbose_name = 'Demande Urgence Sang'