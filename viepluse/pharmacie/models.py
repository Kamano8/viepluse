from django.db import models


class Medicament(models.Model):
    """
    Catalogue des médicaments
    """
    CATEGORIES = [
        ('ANTIBIOTIQUE', 'Antibiotique'),
        ('ANALGESIQUE', 'Analgésique'),
        ('ANTIMALARIA', 'Antipaludéen'),
        ('CARDIOVASCULAIRE', 'Cardiovasculaire'),
        ('DIABETE', 'Diabète'),
        ('VITAMINES', 'Vitamines & Compléments'),
        ('VACCIN', 'Vaccin'),
        ('URGENCE', 'Médicament d\'urgence'),
        ('AUTRE', 'Autre'),
    ]

    nom_dci = models.CharField(
        max_length=200,
        verbose_name='Nom DCI (générique)'
    )
    nom_commercial = models.CharField(
        max_length=200, blank=True,
        verbose_name='Nom commercial'
    )
    categorie = models.CharField(
        max_length=30, choices=CATEGORIES,
        default='AUTRE'
    )
    unite = models.CharField(
        max_length=50,
        verbose_name='Unité (comprimé, flacon...)'
    )
    description = models.TextField(blank=True)
    liste_oms = models.BooleanField(
        default=False,
        verbose_name='Liste essentielle OMS'
    )
    date_ajout = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Médicament'
        ordering = ['nom_dci']

    def __str__(self):
        return f"{self.nom_dci} ({self.unite})"


class StockMedicament(models.Model):
    """
    Stock de médicaments par hôpital
    """
    medicament = models.ForeignKey(
        Medicament, on_delete=models.CASCADE,
        related_name='stocks'
    )
    hopital = models.ForeignKey(
        'hopital.Hopital', on_delete=models.CASCADE,
        related_name='stocks_medicaments'
    )
    quantite = models.IntegerField(default=0)
    seuil_minimum = models.IntegerField(
        default=10,
        verbose_name='Seuil d\'alerte minimum'
    )
    date_peremption = models.DateField(
        null=True, blank=True,
        verbose_name='Date de péremption'
    )
    alerte_active = models.BooleanField(default=False)
    date_mise_a_jour = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['medicament', 'hopital']
        verbose_name = 'Stock Médicament'

    def __str__(self):
        return f"{self.medicament.nom_dci} — {self.hopital.nom}"

    def save(self, *args, **kwargs):
        # Activer alerte si stock bas
        self.alerte_active = self.quantite <= self.seuil_minimum
        super().save(*args, **kwargs)

    @property
    def pourcentage_stock(self):
        if self.seuil_minimum == 0:
            return 100
        return min(
            int((self.quantite / (self.seuil_minimum * 3)) * 100),
            100
        )

    @property
    def statut_stock(self):
        if self.quantite == 0:
            return 'vide'
        if self.quantite <= self.seuil_minimum:
            return 'critique'
        if self.quantite <= self.seuil_minimum * 2:
            return 'bas'
        return 'ok'


class CommandeMedicament(models.Model):
    """
    Commande de médicaments
    """
    STATUTS = [
        ('EN_ATTENTE', 'En attente'),
        ('CONFIRMEE', 'Confirmée'),
        ('EN_LIVRAISON', 'En livraison'),
        ('LIVREE', 'Livrée'),
        ('ANNULEE', 'Annulée'),
    ]

    medicament = models.ForeignKey(
        Medicament, on_delete=models.CASCADE
    )
    hopital = models.ForeignKey(
        'hopital.Hopital', on_delete=models.CASCADE,
        related_name='commandes_medicaments'
    )
    quantite_commandee = models.IntegerField()
    fournisseur = models.CharField(max_length=200, blank=True)
    statut = models.CharField(
        max_length=20, choices=STATUTS,
        default='EN_ATTENTE'
    )
    commande_par = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.SET_NULL, null=True
    )
    date_commande = models.DateTimeField(auto_now_add=True)
    date_livraison_prevue = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['-date_commande']
        verbose_name = 'Commande Médicament'

    def __str__(self):
        return (
            f"Commande {self.medicament.nom_dci} "
            f"x{self.quantite_commandee}"
        )


class MouvementStock(models.Model):
    """
    Historique des mouvements de stock
    """
    TYPES = [
        ('ENTREE', 'Entrée stock'),
        ('SORTIE', 'Sortie stock'),
        ('AJUSTEMENT', 'Ajustement'),
        ('PEREMPTION', 'Retrait péremption'),
    ]

    stock = models.ForeignKey(
        StockMedicament, on_delete=models.CASCADE,
        related_name='mouvements'
    )
    type_mouvement = models.CharField(
        max_length=20, choices=TYPES
    )
    quantite = models.IntegerField()
    quantite_avant = models.IntegerField()
    quantite_apres = models.IntegerField()
    motif = models.TextField(blank=True)
    effectue_par = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.SET_NULL, null=True
    )
    date = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date']