import uuid
from django.db import models
from django.contrib.auth.models import AbstractUser


class CustomUser(AbstractUser):
    """
    Modèle utilisateur personnalisé pour ViePlus.
    Chaque utilisateur a un rôle qui détermine
    son interface et ses permissions.
    """

    ROLES = [
        ('DIRECTEUR', 'Directeur Hôpital'),
        ('MEDECIN', 'Médecin'),
        ('INFIRMIER', 'Infirmier'),
        ('AMBULANCIER', 'Ambulancier'),
        ('LABORANTIN', 'Laborantin'),
        ('PATIENT', 'Patient'),
        ('MINISTERE', 'Ministère Santé'),
        ('ADMIN', 'Administrateur Plateforme'),
    ]

    # Rôle de l'utilisateur
    role = models.CharField(
        max_length=20,
        choices=ROLES,
        default='PATIENT',
        verbose_name='Rôle'
    )

    # Hôpital associé (sauf patient et admin)
    hopital = models.ForeignKey(
        'hopital.Hopital',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='personnel',
        verbose_name='Hôpital'
    )

    # Informations supplémentaires
    telephone = models.CharField(
        max_length=20,
        blank=True,
        verbose_name='Téléphone'
    )
    photo = models.ImageField(
        upload_to='photos/users/',
        blank=True,
        null=True,
        verbose_name='Photo'
    )
    is_verified = models.BooleanField(
        default=False,
        verbose_name='Compte vérifié'
    )
    date_modification = models.DateTimeField(
        auto_now=True,
        verbose_name='Dernière modification'
    )

    class Meta:
        verbose_name = 'Utilisateur'
        verbose_name_plural = 'Utilisateurs'

    def __str__(self):
        return f"{self.get_full_name()} ({self.get_role_display()})"

    def get_dashboard_url(self):
        """
        Retourne l'URL du dashboard selon le rôle
        """
        urls = {
            'DIRECTEUR': '/hopital/',
            'MEDECIN': '/medecin/',
            'INFIRMIER': '/medecin/',
            'AMBULANCIER': '/ambulancier/',
            'LABORANTIN': '/labo/',
            'PATIENT': '/patient/',
            'MINISTERE': '/ministere/',
            'ADMIN': '/admin-panel/',
        }
        return urls.get(self.role, '/')

    @property
    def est_personnel_medical(self):
        return self.role in ['MEDECIN', 'INFIRMIER', 'LABORANTIN']

    @property
    def est_admin(self):
        return self.role == 'ADMIN'

    @property
    def est_patient(self):
        return self.role == 'PATIENT'


class Notification(models.Model):
    """
    Notifications système pour chaque utilisateur
    """
    TYPES = [
        ('URGENCE', 'Urgence'),
        ('STOCK', 'Stock critique'),
        ('LABO', 'Résultat laboratoire'),
        ('RDV', 'Rendez-vous'),
        ('SYSTEME', 'Système'),
        ('INFO', 'Information'),
    ]

    destinataire = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='notifications'
    )
    type = models.CharField(max_length=20, choices=TYPES)
    titre = models.CharField(max_length=200)
    message = models.TextField()
    lue = models.BooleanField(default=False)
    lien = models.CharField(max_length=200, blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date_creation']
        verbose_name = 'Notification'

    def __str__(self):
        return f"{self.titre} → {self.destinataire.get_full_name()}"