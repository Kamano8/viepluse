from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.utils import timezone
from viepluse.accounts.decorators import role_required
from viepluse.patient.models import Patient
from .models import Consultation, Ordonnance, RendezVous
from .forms import FormulaireConsultation, FormulaireOrdonnance


@role_required('MEDECIN', 'INFIRMIER')
def vue_dashboard_medecin(request):
    """
    Tableau de bord principal du médecin
    """
    medecin = request.user

    # Consultations du jour
    aujourd_hui = timezone.now().date()
    consultations_jour = Consultation.objects.filter(
        medecin=medecin,
        date__date=aujourd_hui
    ).count()

    # RDV du jour
    rdv_jour = RendezVous.objects.filter(
        medecin=medecin,
        date_rdv__date=aujourd_hui,
        statut='CONFIRME'
    ).order_by('date_rdv')

    # Total patients suivis
    total_patients = Patient.objects.filter(
        consultations__medecin=medecin
    ).distinct().count()

    # Ordonnances actives
    ordonnances_actives = Ordonnance.objects.filter(
        medecin=medecin,
        statut='ACTIVE'
    ).count()

    # Dernières consultations
    dernieres_consultations = Consultation.objects.filter(
        medecin=medecin
    ).select_related('patient').order_by('-date')[:5]

    contexte = {
        'consultations_jour': consultations_jour,
        'rdv_jour': rdv_jour,
        'total_patients': total_patients,
        'ordonnances_actives': ordonnances_actives,
        'dernieres_consultations': dernieres_consultations,
        'titre_page': 'Tableau de bord',
        'sous_titre': f'Dr. {medecin.get_full_name()}',
    }
    return render(request, 'medecin/dashboard.html', contexte)


@role_required('MEDECIN', 'INFIRMIER')
def vue_liste_patients(request):
    """
    Liste de tous les patients du médecin
    """
    recherche = request.GET.get('q', '')

    patients = Patient.objects.filter(
        consultations__medecin=request.user
    ).distinct()

    if recherche:
        patients = patients.filter(
            nom__icontains=recherche
        ) | patients.filter(
            prenom__icontains=recherche
        )

    return render(request, 'medecin/patients.html', {
        'patients': patients,
        'recherche': recherche,
        'titre_page': 'Mes Patients',
    })


@role_required('MEDECIN', 'INFIRMIER')
def vue_dossier_patient(request, patient_id):
    """
    Dossier complet d'un patient
    """
    patient = get_object_or_404(Patient, id=patient_id)
    consultations = Consultation.objects.filter(
        patient=patient
    ).order_by('-date')
    ordonnances = Ordonnance.objects.filter(
        patient=patient
    ).order_by('-date_emission')
    signes_vitaux = patient.signes_vitaux.all()[:10]

    return render(request, 'medecin/dossier_patient.html', {
        'patient': patient,
        'consultations': consultations,
        'ordonnances': ordonnances,
        'signes_vitaux': signes_vitaux,
        'titre_page': f'Dossier — {patient.nom_complet}',
    })


@role_required('MEDECIN', 'INFIRMIER')
def vue_nouvelle_consultation(request):
    """
    Créer une nouvelle consultation
    """
    # Pré-sélectionner patient si passé en paramètre
    patient_id = request.GET.get('patient')
    initial = {}
    if patient_id:
        initial['patient'] = patient_id

    if request.method == 'POST':
        form = FormulaireConsultation(request.POST, request.FILES)
        if form.is_valid():
            consultation = form.save(commit=False)
            consultation.medecin = request.user
            if request.user.hopital:
                consultation.hopital = request.user.hopital
            consultation.save()
            messages.success(
                request,
                f'✅ Consultation enregistrée pour '
                f'{consultation.patient.nom_complet}'
            )
            # Proposer de créer ordonnance
            return redirect(
                'medecin_dossier_patient',
                patient_id=consultation.patient.id
            )
    else:
        form = FormulaireConsultation(initial=initial)

    # Tous les patients pour le select
    patients = Patient.objects.all().order_by('nom')

    return render(request, 'medecin/consultation.html', {
        'form': form,
        'patients': patients,
        'titre_page': 'Nouvelle Consultation',
    })


@role_required('MEDECIN', 'INFIRMIER')
def vue_ordonnances(request):
    """
    Liste des ordonnances du médecin
    """
    statut = request.GET.get('statut', '')
    ordonnances = Ordonnance.objects.filter(
        medecin=request.user
    ).select_related('patient').order_by('-date_emission')

    if statut:
        ordonnances = ordonnances.filter(statut=statut)

    return render(request, 'medecin/ordonnances.html', {
        'ordonnances': ordonnances,
        'statut_filtre': statut,
        'titre_page': 'Mes Ordonnances',
    })


@role_required('MEDECIN', 'INFIRMIER')
def vue_nouvelle_ordonnance(request):
    """
    Rédiger une nouvelle ordonnance
    """
    patient_id = request.GET.get('patient')
    initial = {}
    if patient_id:
        initial['patient'] = patient_id

    if request.method == 'POST':
        form = FormulaireOrdonnance(request.POST)
        if form.is_valid():
            ordonnance = form.save(commit=False)
            ordonnance.medecin = request.user
            ordonnance.save()
            messages.success(
                request,
                f'✅ Ordonnance {ordonnance.numero} créée !'
            )
            return redirect('medecin_ordonnances')
    else:
        form = FormulaireOrdonnance(initial=initial)

    return render(request, 'medecin/nouvelle_ordonnance.html', {
        'form': form,
        'titre_page': 'Nouvelle Ordonnance',
    })


@role_required('MEDECIN', 'INFIRMIER')
def vue_planning(request):
    """
    Planning et rendez-vous du médecin
    """
    from datetime import date, timedelta
    aujourd_hui = date.today()
    # RDV des 7 prochains jours
    rdv_semaine = RendezVous.objects.filter(
        medecin=request.user,
        date_rdv__date__gte=aujourd_hui,
        date_rdv__date__lte=aujourd_hui + timedelta(days=7)
    ).select_related('patient').order_by('date_rdv')

    return render(request, 'medecin/planning.html', {
        'rdv_semaine': rdv_semaine,
        'titre_page': 'Mon Planning',
    })