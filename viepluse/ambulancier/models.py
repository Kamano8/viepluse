from django.db import models


class Ambulance(models.Model):
    """
    Véhicule médical du réseau ViePlus
    """
    TYPES = [
        ('AMBULANCE', 'Ambulance classique'),
        ('MOTO', 'Moto-ambulance'),
        ('BATEAU', 'Ambulance fluviale'),
        ('4X4', 'Véhicule 4x4 médical'),
    ]
    STATUTS = [
        ('DISPONIBLE', 'Disponible'),
        ('EN_MISSION', 'En mission'),
        ('MAINTENANCE', 'En maintenance'),
        ('HORS_SERVICE', 'Hors service'),
    ]

    immatriculation = models.CharField(
        max_length=20, unique=True,
        verbose_name='Immatriculation'
    )
    type = models.CharField(
        max_length=20, choices=TYPES,
        default='AMBULANCE'
    )
    hopital = models.ForeignKey(
        'hopital.Hopital',
        on_delete=models.CASCADE,
        related_name='ambulances'
    )
    statut = models.CharField(
        max_length=20, choices=STATUTS,
        default='DISPONIBLE'
    )
    gps_lat = models.DecimalField(
        max_digits=9, decimal_places=6,
        null=True, blank=True
    )
    gps_lng = models.DecimalField(
        max_digits=9, decimal_places=6,
        null=True, blank=True
    )
    conducteur = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='ambulances_conduite'
    )
    niveau_carburant = models.IntegerField(default=100)
    derniere_position = models.DateTimeField(null=True, blank=True)
    date_ajout = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Ambulance'
        ordering = ['statut', 'immatriculation']

    def __str__(self):
        return f"{self.immatriculation} ({self.get_type_display()})"

    @property
    def est_disponible(self):
        return self.statut == 'DISPONIBLE'