import qrcode
import io
import uuid
from django.db import models
from django.core.files import File
from PIL import Image


class Patient(models.Model):
    """
    Dossier médical complet d'un patient ViePlus
    """
    GROUPES_SANGUINS = [
        ('A+', 'A+'), ('A-', 'A-'),
        ('B+', 'B+'), ('B-', 'B-'),
        ('AB+', 'AB+'), ('AB-', 'AB-'),
        ('O+', 'O+'), ('O-', 'O-'),
        ('INC', 'Inconnu'),
    ]
    SEXES = [
        ('M', 'Masculin'),
        ('F', 'Féminin'),
    ]
    STATUTS = [
        ('ACTIF', 'Actif'),
        ('HOSPITALISE', 'Hospitalisé'),
        ('SORTI', 'Sorti'),
        ('DECEDE', 'Décédé'),
    ]

    # Identifiant unique
    code_patient = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False,
        verbose_name='Code Patient'
    )

    # Lien utilisateur (optionnel)
    user = models.OneToOneField(
        'accounts.CustomUser',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='dossier_patient',
        verbose_name='Compte utilisateur'
    )

    # Informations personnelles
    nom = models.CharField(max_length=100, verbose_name='Nom')
    prenom = models.CharField(max_length=100, verbose_name='Prénom')
    date_naissance = models.DateField(verbose_name='Date de naissance')
    sexe = models.CharField(
        max_length=1, choices=SEXES,
        verbose_name='Sexe'
    )
    photo = models.ImageField(
        upload_to='patients/photos/',
        blank=True, null=True,
        verbose_name='Photo'
    )

    # Informations médicales vitales
    groupe_sanguin = models.CharField(
        max_length=3,
        choices=GROUPES_SANGUINS,
        default='INC',
        verbose_name='Groupe sanguin'
    )
    allergies = models.TextField(
        blank=True,
        verbose_name='Allergies connues'
    )
    maladies_chroniques = models.TextField(
        blank=True,
        verbose_name='Maladies chroniques'
    )
    medicaments_en_cours = models.TextField(
        blank=True,
        verbose_name='Médicaments en cours'
    )
    antecedents_chirurgicaux = models.TextField(
        blank=True,
        verbose_name='Antécédents chirurgicaux'
    )

    # Contact
    telephone = models.CharField(
        max_length=20,
        verbose_name='Téléphone'
    )
    adresse = models.TextField(
        blank=True,
        verbose_name='Adresse'
    )
    ville = models.CharField(
        max_length=100,
        default='Conakry',
        verbose_name='Ville'
    )
    pays = models.CharField(
        max_length=100,
        default='Guinée',
        verbose_name='Pays'
    )

    # Contact urgence
    contact_urgence_nom = models.CharField(
        max_length=100,
        verbose_name='Contact urgence — Nom'
    )
    contact_urgence_tel = models.CharField(
        max_length=20,
        verbose_name='Contact urgence — Téléphone'
    )
    contact_urgence_lien = models.CharField(
        max_length=50,
        blank=True,
        verbose_name='Lien (père, mère, conjoint...)'
    )

    # QR Code
    qr_code = models.ImageField(
        upload_to='patients/qrcodes/',
        blank=True, null=True,
        verbose_name='QR Code'
    )

    # Statut
    statut = models.CharField(
        max_length=20,
        choices=STATUTS,
        default='ACTIF',
        verbose_name='Statut'
    )

    # Hôpital référent
    hopital_referent = models.ForeignKey(
        'hopital.Hopital',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        verbose_name='Hôpital référent'
    )

    # Dates
    date_creation = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Date création dossier'
    )
    date_modification = models.DateTimeField(
        auto_now=True,
        verbose_name='Dernière modification'
    )

    class Meta:
        verbose_name = 'Patient'
        verbose_name_plural = 'Patients'
        ordering = ['nom', 'prenom']

    def __str__(self):
        return f"{self.nom} {self.prenom} ({self.code_patient})"

    @property
    def nom_complet(self):
        return f"{self.prenom} {self.nom}"

    @property
    def age(self):
        from datetime import date
        today = date.today()
        born = self.date_naissance
        return today.year - born.year - (
            (today.month, today.day) < (born.month, born.day)
        )

    @property
    def initiales(self):
        return f"{self.prenom[0]}{self.nom[0]}".upper()

    def generer_qr_code(self):
        """
        Génère le QR Code du patient avec ses infos vitales
        """
        donnees = (
            f"VIEPLUSE PATIENT\n"
            f"Nom: {self.nom_complet}\n"
            f"Groupe sanguin: {self.groupe_sanguin}\n"
            f"Allergies: {self.allergies or 'Aucune connue'}\n"
            f"Code: {self.code_patient}\n"
            f"Tel urgence: {self.contact_urgence_tel}"
        )
        qr = qrcode.QRCode(version=1, box_size=10, border=4)
        qr.add_data(donnees)
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")
        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)
        nom_fichier = f"qr_{self.code_patient}.png"
        self.qr_code.save(nom_fichier, File(buffer), save=False)

    def save(self, *args, **kwargs):
        # Générer QR Code si pas encore fait
        if not self.qr_code:
            self.generer_qr_code()
        super().save(*args, **kwargs)


class SigneVital(models.Model):
    """
    Constantes vitales mesurées à chaque consultation
    """
    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name='signes_vitaux'
    )
    date_mesure = models.DateTimeField(auto_now_add=True)
    tension_systolique = models.IntegerField(
        null=True, blank=True,
        verbose_name='Tension systolique (mmHg)'
    )
    tension_diastolique = models.IntegerField(
        null=True, blank=True,
        verbose_name='Tension diastolique (mmHg)'
    )
    frequence_cardiaque = models.IntegerField(
        null=True, blank=True,
        verbose_name='Fréquence cardiaque (bpm)'
    )
    temperature = models.DecimalField(
        max_digits=4, decimal_places=1,
        null=True, blank=True,
        verbose_name='Température (°C)'
    )
    poids = models.DecimalField(
        max_digits=5, decimal_places=1,
        null=True, blank=True,
        verbose_name='Poids (kg)'
    )
    taille = models.DecimalField(
        max_digits=5, decimal_places=1,
        null=True, blank=True,
        verbose_name='Taille (cm)'
    )
    saturation_oxygene = models.IntegerField(
        null=True, blank=True,
        verbose_name='Saturation O2 (%)'
    )
    mesure_par = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.SET_NULL,
        null=True
    )

    class Meta:
        ordering = ['-date_mesure']
        verbose_name = 'Signe Vital'

    @property
    def imc(self):
        if self.poids and self.taille:
            taille_m = float(self.taille) / 100
            return round(float(self.poids) / (taille_m ** 2), 1)
        return None


class Vaccination(models.Model):
    """
    Carnet de vaccination numérique
    """
    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name='vaccinations'
    )
    vaccin = models.CharField(max_length=200, verbose_name='Vaccin')
    date_vaccination = models.DateField(verbose_name='Date')
    dose = models.CharField(
        max_length=20, blank=True,
        verbose_name='Dose (1ère, 2ème, rappel...)'
    )
    lot = models.CharField(
        max_length=50, blank=True,
        verbose_name='Numéro de lot'
    )
    administre_par = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.SET_NULL,
        null=True
    )
    hopital = models.ForeignKey(
        'hopital.Hopital',
        on_delete=models.SET_NULL,
        null=True
    )
    prochain_rappel = models.DateField(
        null=True, blank=True,
        verbose_name='Prochain rappel'
    )

    class Meta:
        ordering = ['-date_vaccination']
        verbose_name = 'Vaccination'