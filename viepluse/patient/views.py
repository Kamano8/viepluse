from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from viepluse.accounts.decorators import role_required
from .models import Patient, SigneVital, Vaccination
from .forms import FormulairePatient


@role_required('PATIENT', 'MEDECIN', 'INFIRMIER', 'DIRECTEUR', 'ADMIN')
def vue_espace_patient(request):
    """
    Tableau de bord de l'espace patient
    """
    # Récupérer le dossier du patient connecté
    try:
        patient = Patient.objects.get(user=request.user)
    except Patient.DoesNotExist:
        patient = None

    contexte = {
        'patient': patient,
        'titre_page': 'Mon Espace',
    }
    return render(request, 'patient/accueil.html', contexte)


@role_required('PATIENT', 'MEDECIN', 'INFIRMIER', 'ADMIN')
def vue_mon_dossier(request):
    """
    Dossier médical complet du patient
    """
    try:
        patient = Patient.objects.get(user=request.user)
        signes_vitaux = patient.signes_vitaux.all()[:5]
        vaccinations = patient.vaccinations.all()
    except Patient.DoesNotExist:
        patient = None
        signes_vitaux = []
        vaccinations = []

    contexte = {
        'patient': patient,
        'signes_vitaux': signes_vitaux,
        'vaccinations': vaccinations,
        'titre_page': 'Mon Dossier Médical',
    }
    return render(request, 'patient/dossier.html', contexte)


@role_required('PATIENT', 'MEDECIN', 'INFIRMIER', 'ADMIN')
def vue_mes_consultations(request):
    """
    Historique des consultations du patient
    """
    try:
        patient = Patient.objects.get(user=request.user)
        from viepluse.medecin.models import Consultation
        consultations = Consultation.objects.filter(
            patient=patient
        ).order_by('-date')
    except Exception:
        patient = None
        consultations = []

    return render(request, 'patient/consultations.html', {
        'patient': patient,
        'consultations': consultations,
        'titre_page': 'Mes Consultations',
    })


@role_required('PATIENT', 'MEDECIN', 'INFIRMIER', 'ADMIN')
def vue_mes_ordonnances(request):
    """
    Ordonnances actives du patient
    """
    try:
        patient = Patient.objects.get(user=request.user)
        from viepluse.medecin.models import Ordonnance
        ordonnances = Ordonnance.objects.filter(
            patient=patient
        ).order_by('-date_emission')
    except Exception:
        patient = None
        ordonnances = []

    return render(request, 'patient/ordonnances.html', {
        'patient': patient,
        'ordonnances': ordonnances,
        'titre_page': 'Mes Ordonnances',
    })


@role_required('PATIENT')
def vue_prendre_rdv(request):
    """
    Prise de rendez-vous en ligne
    """
    return render(request, 'patient/rdv.html', {
        'titre_page': 'Prendre Rendez-vous',
    })


@role_required('PATIENT')
def vue_creer_dossier(request):
    """
    Création du dossier patient si pas encore fait
    """
    # Vérifier si dossier existe déjà
    if hasattr(request.user, 'dossier_patient'):
        messages.info(request, 'Vous avez déjà un dossier médical.')
        return redirect('patient_accueil')

    if request.method == 'POST':
        form = FormulairePatient(request.POST, request.FILES)
        if form.is_valid():
            patient = form.save(commit=False)
            patient.user = request.user
            patient.save()
            messages.success(
                request,
                '✅ Votre dossier médical a été créé avec succès !'
            )
            return redirect('patient_dossier')
    else:
        # Pré-remplir avec infos du compte
        form = FormulairePatient(initial={
            'nom': request.user.last_name,
            'prenom': request.user.first_name,
            'telephone': request.user.telephone,
        })

    return render(request, 'patient/creer_dossier.html', {
        'form': form,
        'titre_page': 'Créer mon Dossier',
    })