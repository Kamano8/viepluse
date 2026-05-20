from django.db import models
from django.utils import timezone


class LogAudit(models.Model):
    """
    Journal de toutes les actions sur la plateforme ViePlus
    """
    ACTIONS = [
        ('CREATE', 'Création'),
        ('UPDATE', 'Modification'),
        ('DELETE', 'Suppression'),
        ('LOGIN', 'Connexion'),
        ('LOGOUT', 'Déconnexion'),
        ('ACCESS', 'Accès'),
        ('EXPORT', 'Export données'),
        ('CONFIG', 'Configuration'),
        ('DISPATCH', 'Dispatch urgence'),
        ('VALIDER', 'Validation'),
        ('SUSPENDRE', 'Suspension'),
    ]

    utilisateur = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        verbose_name='Utilisateur'
    )
    action = models.CharField(
        max_length=20,
        choices=ACTIONS,
        verbose_name='Action'
    )
    module = models.CharField(
        max_length=50,
        verbose_name='Module'
    )
    description = models.TextField(
        verbose_name='Description'
    )
    ip_address = models.GenericIPAddressField(
        null=True, blank=True,
        verbose_name='Adresse IP'
    )
    date_heure = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Date et heure'
    )

    class Meta:
        ordering = ['-date_heure']
        verbose_name = 'Log Audit'

    def __str__(self):
        return (
            f"{self.get_action_display()} — "
            f"{self.module} — "
            f"{self.date_heure.strftime('%d/%m %H:%M')}"
        )

    @classmethod
    def enregistrer(cls, user, action, module, description, request=None):
        """
        Méthode rapide pour enregistrer un log
        """
        ip = None
        if request:
            ip = (
                request.META.get('HTTP_X_FORWARDED_FOR', '').split(',')[0]
                or request.META.get('REMOTE_ADDR')
            )
        cls.objects.create(
            utilisateur=user,
            action=action,
            module=module,
            description=description,
            ip_address=ip
        )


class ConfigurationSysteme(models.Model):
    """
    Paramètres de configuration de la plateforme
    """
    CATEGORIES = [
        ('GENERAL', 'Paramètres Généraux'),
        ('SMS', 'Configuration SMS'),
        ('EMAIL', 'Configuration Email'),
        ('ALERTE', 'Seuils Alertes'),
        ('API', 'Clés API externes'),
        ('SECURITE', 'Sécurité'),
    ]

    cle = models.CharField(
        max_length=100, unique=True,
        verbose_name='Clé'
    )
    valeur = models.TextField(verbose_name='Valeur')
    description = models.TextField(
        blank=True,
        verbose_name='Description'
    )
    categorie = models.CharField(
        max_length=20,
        choices=CATEGORIES,
        default='GENERAL'
    )
    est_secret = models.BooleanField(
        default=False,
        verbose_name='Valeur secrète'
    )
    modifie_par = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.SET_NULL,
        null=True, blank=True
    )
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Configuration'
        ordering = ['categorie', 'cle']

    def __str__(self):
        return f"{self.cle} = {'***' if self.est_secret else self.valeur}"


class TicketSupport(models.Model):
    """
    Tickets de support des hôpitaux
    """
    STATUTS = [
        ('OUVERT', 'Ouvert'),
        ('EN_COURS', 'En cours de traitement'),
        ('RESOLU', 'Résolu'),
        ('FERME', 'Fermé'),
    ]
    PRIORITES = [
        ('BASSE', 'Basse'),
        ('NORMALE', 'Normale'),
        ('HAUTE', 'Haute'),
        ('CRITIQUE', 'Critique'),
    ]

    hopital = models.ForeignKey(
        'hopital.Hopital',
        on_delete=models.CASCADE,
        related_name='tickets'
    )
    sujet = models.CharField(max_length=200)
    description = models.TextField()
    statut = models.CharField(
        max_length=20,
        choices=STATUTS,
        default='OUVERT'
    )
    priorite = models.CharField(
        max_length=20,
        choices=PRIORITES,
        default='NORMALE'
    )
    assigne_a = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='tickets_assignes'
    )
    cree_par = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='tickets_crees'
    )
    date_creation = models.DateTimeField(auto_now_add=True)
    date_resolution = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-date_creation']
        verbose_name = 'Ticket Support'

    def __str__(self):
        return f"#{self.id} — {self.sujet}"


class MessageInterne(models.Model):
    """
    Messagerie interne — Admin vers hôpitaux/utilisateurs
    """
    TYPES = [
        ('INFO', 'Information générale'),
        ('ALERTE', 'Alerte importante'),
        ('CONFIG', 'Configuration requise'),
        ('MAINTENANCE', 'Maintenance système'),
        ('URGENT', 'Message urgent'),
    ]
    CIBLES = [
        ('TOUS', 'Tous les utilisateurs'),
        ('HOPITAL', 'Un hôpital spécifique'),
        ('ROLE', 'Un rôle spécifique'),
        ('UTILISATEUR', 'Un utilisateur spécifique'),
    ]

    # Expéditeur
    expediteur = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.CASCADE,
        related_name='messages_envoyes'
    )

    # Sujet & contenu
    type_message = models.CharField(
        max_length=20,
        choices=TYPES,
        default='INFO'
    )
    sujet = models.CharField(
        max_length=200,
        verbose_name='Sujet'
    )
    contenu = models.TextField(verbose_name='Contenu')

    # Cible
    cible = models.CharField(
        max_length=20,
        choices=CIBLES,
        default='TOUS'
    )
    hopital_cible = models.ForeignKey(
        'hopital.Hopital',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        verbose_name='Hôpital cible'
    )
    role_cible = models.CharField(
        max_length=20,
        blank=True,
        verbose_name='Rôle cible'
    )
    utilisateur_cible = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='messages_recus_directs',
        verbose_name='Utilisateur cible'
    )

    # Dates
    date_envoi = models.DateTimeField(auto_now_add=True)
    date_expiration = models.DateField(
        null=True, blank=True,
        verbose_name='Expire le'
    )

    # Stats
    nb_destinataires = models.IntegerField(default=0)
    nb_lus = models.IntegerField(default=0)

    class Meta:
        ordering = ['-date_envoi']
        verbose_name = 'Message Interne'

    def __str__(self):
        return f"{self.sujet} — {self.date_envoi.strftime('%d/%m/%Y')}"

    def get_destinataires(self):
        """
        Retourne la liste des destinataires selon la cible
        """
        from viepluse.accounts.models import CustomUser
        if self.cible == 'TOUS':
            return CustomUser.objects.filter(is_active=True)
        elif self.cible == 'HOPITAL' and self.hopital_cible:
            return CustomUser.objects.filter(
                hopital=self.hopital_cible,
                is_active=True
            )
        elif self.cible == 'ROLE' and self.role_cible:
            return CustomUser.objects.filter(
                role=self.role_cible,
                is_active=True
            )
        elif self.cible == 'UTILISATEUR' and self.utilisateur_cible:
            return CustomUser.objects.filter(
                id=self.utilisateur_cible.id
            )
        return CustomUser.objects.none()

    def envoyer(self):
        """
        Crée une notification pour chaque destinataire
        """
        from viepluse.accounts.models import Notification
        destinataires = self.get_destinataires()
        couleurs_type = {
            'URGENT': 'URGENCE',
            'ALERTE': 'SYSTEME',
            'CONFIG': 'SYSTEME',
            'MAINTENANCE': 'SYSTEME',
            'INFO': 'INFO',
        }
        for user in destinataires:
            Notification.objects.create(
                destinataire=user,
                type=couleurs_type.get(self.type_message, 'INFO'),
                titre=f"[{self.get_type_message_display()}] {self.sujet}",
                message=self.contenu[:200],
                lien='/auth/notifications/'
            )
        self.nb_destinataires = destinataires.count()
        self.save()
        return self.nb_destinataires


class LectureMessage(models.Model):
    """
    Suivi des lectures de messages
    """
    message = models.ForeignKey(
        MessageInterne,
        on_delete=models.CASCADE,
        related_name='lectures'
    )
    utilisateur = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.CASCADE
    )
    date_lecture = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['message', 'utilisateur']


class VideoConference(models.Model):
    """
    Vidéo conférence Admin → Directeurs des hôpitaux
    """
    STATUTS = [
        ('PLANIFIEE', 'Planifiée'),
        ('EN_COURS', 'En cours'),
        ('TERMINEE', 'Terminée'),
        ('ANNULEE', 'Annulée'),
    ]

    titre = models.CharField(max_length=200, verbose_name='Titre')
    description = models.TextField(blank=True)
    organisateur = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.CASCADE,
        related_name='conferences_organisees'
    )
    date_debut = models.DateTimeField(verbose_name='Date et heure')
    duree_minutes = models.IntegerField(
        default=60,
        verbose_name='Durée (minutes)'
    )
    statut = models.CharField(
        max_length=20,
        choices=STATUTS,
        default='PLANIFIEE'
    )
    # Lien WebRTC unique
    code_session = models.UUIDField(
        default=__import__('uuid').uuid4,
        unique=True
    )
    # Participants — tous les directeurs ou hôpitaux spécifiques
    tous_directeurs = models.BooleanField(
        default=True,
        verbose_name='Tous les directeurs'
    )
    hopitaux_invites = models.ManyToManyField(
        'hopital.Hopital',
        blank=True,
        verbose_name='Hôpitaux invités'
    )
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date_debut']
        verbose_name = 'Vidéo Conférence'

    def __str__(self):
        return f"{self.titre} — {self.date_debut.strftime('%d/%m %H:%M')}"

    @property
    def lien_session(self):
        return f"/admin-panel/conference/{self.code_session}/"

    def notifier_directeurs(self):
        """Envoie notification à tous les directeurs invités"""
        from viepluse.accounts.models import CustomUser, Notification
        directeurs = CustomUser.objects.filter(
            role='DIRECTEUR',
            is_active=True
        )
        for d in directeurs:
            Notification.objects.create(
                destinataire=d,
                type='INFO',
                titre=f'📹 Vidéo conférence : {self.titre}',
                message=(
                    f'Vous êtes invité à une vidéo conférence le '
                    f'{self.date_debut.strftime("%d/%m/%Y à %H:%M")}. '
                    f'Cliquez pour rejoindre.'
                ),
                lien=self.lien_session
            )

    def notifier_tous_utilisateurs(self):
        """Envoie notification à tous les utilisateurs actifs (tous les rôles)"""
        from viepluse.accounts.models import CustomUser, Notification
        utilisateurs = CustomUser.objects.filter(is_active=True).exclude(
            id=self.organisateur.id
        )
        for u in utilisateurs:
            Notification.objects.create(
                destinataire=u,
                type='INFO',
                titre=f'📹 Vidéo conférence : {self.titre}',
                message=(
                    f'Une vidéo conférence aura lieu le '
                    f'{self.date_debut.strftime("%d/%m/%Y à %H:%M")}. '
                    f'Rejoignez-nous !'
                ),
                lien=self.lien_session
            )

    def notifier_hopital(self, hopital):
        """Envoie notification aux utilisateurs d'un hôpital spécifique"""
        from viepluse.accounts.models import CustomUser, Notification
        utilisateurs = CustomUser.objects.filter(
            hopital=hopital,
            is_active=True
        ).exclude(id=self.organisateur.id)
        for u in utilisateurs:
            Notification.objects.create(
                destinataire=u,
                type='INFO',
                titre=f'📹 Vidéo conférence : {self.titre}',
                message=(
                    f'Une vidéo conférence aura lieu le '
                    f'{self.date_debut.strftime("%d/%m/%Y à %H:%M")}. '
                    f'Rejoignez-nous !'
                ),
                lien=self.lien_session
            )