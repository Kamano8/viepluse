from django.db import models


class Hopital(models.Model):
    """
    Modèle principal des hôpitaux du réseau ViePlus
    """
    TYPES = [
        ('CHU', 'Centre Hospitalier Universitaire'),
        ('HOPITAL', 'Hôpital Général'),
        ('CLINIQUE', 'Clinique Privée'),
        ('CENTRE', 'Centre de Santé'),
    ]
    STATUTS = [
        ('ACTIF', 'Actif'),
        ('EN_ATTENTE', 'En attente de validation'),
        ('SUSPENDU', 'Suspendu'),
    ]

    nom = models.CharField(max_length=200, verbose_name='Nom')
    type = models.CharField(max_length=20, choices=TYPES,
                             verbose_name='Type')
    adresse = models.TextField(verbose_name='Adresse')
    ville = models.CharField(max_length=100, verbose_name='Ville')
    pays = models.CharField(max_length=100, default='Guinée',
                             verbose_name='Pays')
    gps_lat = models.DecimalField(max_digits=9, decimal_places=6,
                                   null=True, blank=True)
    gps_lng = models.DecimalField(max_digits=9, decimal_places=6,
                                   null=True, blank=True)
    capacite_lits = models.IntegerField(default=0,
                                         verbose_name='Capacité lits')
    telephone = models.CharField(max_length=20,
                                  verbose_name='Téléphone')
    email = models.EmailField(blank=True, verbose_name='Email')
    statut = models.CharField(max_length=20, choices=STATUTS,
                               default='EN_ATTENTE',
                               verbose_name='Statut')
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Hôpital'
        verbose_name_plural = 'Hôpitaux'
        ordering = ['nom']

    def __str__(self):
        return f"{self.nom} — {self.ville}"

    @property
    def lits_libres(self):
        return self.lits.filter(statut='LIBRE').count()

    @property
    def lits_occupes(self):
        return self.lits.filter(statut='OCCUPE').count()

    @property
    def taux_occupation(self):
        if self.capacite_lits == 0:
            return 0
        return round((self.lits_occupes / self.capacite_lits) * 100)


class Lit(models.Model):
    STATUTS = [
        ('LIBRE', 'Libre'),
        ('OCCUPE', 'Occupé'),
        ('RESERVE', 'Réservé'),
        ('MAINTENANCE', 'En maintenance'),
    ]
    hopital = models.ForeignKey(
        Hopital, on_delete=models.CASCADE, related_name='lits'
    )
    service = models.CharField(max_length=100)
    numero = models.CharField(max_length=10)
    statut = models.CharField(
        max_length=20, choices=STATUTS, default='LIBRE'
    )
    patient = models.ForeignKey(
        'patient.Patient', null=True, blank=True,
        on_delete=models.SET_NULL
    )
    date_admission = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = 'Lit'
        ordering = ['service', 'numero']

    def __str__(self):
        return f"Lit {self.numero} — {self.service} — {self.hopital.nom}"


class Service(models.Model):
    hopital = models.ForeignKey(
        Hopital, on_delete=models.CASCADE,
        related_name='services'
    )
    nom = models.CharField(max_length=100)
    chef_service = models.ForeignKey(
        'accounts.CustomUser', null=True, blank=True,
        on_delete=models.SET_NULL
    )
    capacite = models.IntegerField(default=0)
    etage = models.CharField(max_length=10, blank=True)

    class Meta:
        verbose_name = 'Service'
        unique_together = ['hopital', 'nom']

    def __str__(self):
        return f"{self.nom} — {self.hopital.nom}"


class TransfertPatient(models.Model):
    """
    Transfert d'un patient entre hôpitaux
    """
    STATUTS = [
        ('EN_ATTENTE', 'En attente'),
        ('CONFIRME', 'Confirmé'),
        ('EFFECTUE', 'Effectué'),
        ('ANNULE', 'Annulé'),
    ]

    patient = models.ForeignKey(
        'patient.Patient',
        on_delete=models.CASCADE,
        related_name='transferts'
    )
    hopital_origine = models.ForeignKey(
        Hopital, on_delete=models.CASCADE,
        related_name='transferts_sortants'
    )
    hopital_destination = models.ForeignKey(
        Hopital, on_delete=models.CASCADE,
        related_name='transferts_entrants'
    )
    motif = models.TextField()
    notes = models.TextField(blank=True)
    date_transfert = models.DateTimeField()
    statut = models.CharField(
        max_length=20, choices=STATUTS,
        default='EN_ATTENTE'
    )
    initie_par = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.SET_NULL,
        null=True
    )
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date_creation']
        verbose_name = 'Transfert Patient'

    def __str__(self):
        return (
            f"{self.patient.nom_complet} : "
            f"{self.hopital_origine.nom} → "
            f"{self.hopital_destination.nom}"
        )        