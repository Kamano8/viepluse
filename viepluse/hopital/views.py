from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.hashers import make_password
from django.http import JsonResponse
from django.db import models # Added for Q object
from django.utils import timezone
from datetime import timedelta # Added for timedelta
from viepluse.accounts.decorators import role_required
from viepluse.accounts.models import CustomUser, Notification
from .models import Hopital, Lit, Service


@role_required('DIRECTEUR')
def vue_dashboard(request):
    """
    Tableau de bord principal avec vraies données
    """
    hopital = request.user.hopital

    if not hopital:
        messages.error(request, 'Aucun hôpital assigné à votre compte.')
        return redirect('connexion')

    # ── Lits ──────────────────────────────────────
    total_lits = Lit.objects.filter(hopital=hopital).count()
    lits_libres = Lit.objects.filter(
        hopital=hopital, statut='LIBRE'
    ).count()
    lits_occupes = Lit.objects.filter(
        hopital=hopital, statut='OCCUPE'
    ).count()
    lits_reserves = Lit.objects.filter(
        hopital=hopital, statut='RESERVE'
    ).count()
    taux_occupation = round(
        (lits_occupes / total_lits * 100) if total_lits > 0 else 0
    )

    # ── Équipe ────────────────────────────────────
    equipe = CustomUser.objects.filter(hopital=hopital).exclude(
        id=request.user.id
    )
    personnel_present = equipe.filter(is_active=True).count()
    nb_medecins = equipe.filter(role='MEDECIN').count()
    nb_infirmiers = equipe.filter(role='INFIRMIER').count()
    nb_ambulanciers = equipe.filter(role='AMBULANCIER').count()

    # ── Urgences ──────────────────────────────────
    from viepluse.urgence.models import AppelUrgence
    aujourd_hui = timezone.now().date()
    urgences_jour = AppelUrgence.objects.filter(
        hopital_destination=hopital,
        date_appel__date=aujourd_hui
    ).count()
    urgences_actives = AppelUrgence.objects.filter(
        hopital_destination=hopital,
        statut__in=['RECU', 'DISPATCHE', 'EN_COURS']
    ).order_by('niveau_triage', '-date_appel')[:5]

    # ── Patients ──────────────────────────────────
    from viepluse.patient.models import Patient
    total_patients = Patient.objects.filter(
        hopital_referent=hopital
    ).count()
    patients_hospitalises = Patient.objects.filter(
        hopital_referent=hopital,
        statut='HOSPITALISE'
    ).count()

    # ── Consultations ─────────────────────────────
    from viepluse.medecin.models import Consultation
    consultations_jour = Consultation.objects.filter(
        hopital=hopital,
        date__date=aujourd_hui
    ).count()
    dernieres_consultations = Consultation.objects.filter(
        hopital=hopital
    ).select_related('patient', 'medecin').order_by('-date')[:5]

    # ── Ambulances ────────────────────────────────
    from viepluse.ambulancier.models import Ambulance
    ambulances = Ambulance.objects.filter(hopital=hopital)
    ambulances_dispo = ambulances.filter(statut='DISPONIBLE').count()

    # ── Graphique 7 jours ─────────────────────────
    from datetime import timedelta
    labels_7j = []
    data_consultations = []
    data_urgences_7j = []
    data_lits = []

    for i in range(6, -1, -1):
        jour = aujourd_hui - timedelta(days=i)
        labels_7j.append(jour.strftime('%a %d/%m'))
        data_consultations.append(
            Consultation.objects.filter(
                hopital=hopital,
                date__date=jour
            ).count()
        )
        data_urgences_7j.append(
            AppelUrgence.objects.filter(
                hopital_destination=hopital,
                date_appel__date=jour
            ).count()
        )
        data_lits.append(
            Lit.objects.filter(
                hopital=hopital,
                statut='OCCUPE'
            ).count()
        )

    # ── Services ──────────────────────────────────
    services = Service.objects.filter(hopital=hopital)

    # ── Stock critique ────────────────────────────
    try:
        from viepluse.pharmacie.models import StockMedicament
        stocks_critiques = StockMedicament.objects.filter(
            hopital=hopital,
            alerte_active=True
        ).select_related('medicament')[:5]
    except Exception:
        stocks_critiques = []

    # ── Sang ──────────────────────────────────────
    try:
        from viepluse.sang.models import StockSang
        stocks_sang = StockSang.objects.filter(hopital=hopital)
        sang_critique = stocks_sang.filter(
            quantite_poches__lte=5
        ).count()
    except Exception:
        stocks_sang = []
        sang_critique = 0

    return render(request, 'hopital/dashboard.html', {
        # Hôpital
        'hopital': hopital,
        # Lits
        'total_lits': total_lits,
        'lits_libres': lits_libres,
        'lits_occupes': lits_occupes,
        'lits_reserves': lits_reserves,
        'taux_occupation': taux_occupation,
        # Équipe
        'personnel_present': personnel_present,
        'nb_medecins': nb_medecins,
        'nb_infirmiers': nb_infirmiers,
        'nb_ambulanciers': nb_ambulanciers,
        # Urgences
        'urgences_jour': urgences_jour,
        'urgences_actives': urgences_actives,
        # Patients
        'total_patients': total_patients,
        'patients_hospitalises': patients_hospitalises,
        # Consultations
        'consultations_jour': consultations_jour,
        'dernieres_consultations': dernieres_consultations,
        # Ambulances
        'ambulances_dispo': ambulances_dispo,
        'total_ambulances': ambulances.count(),
        # Graphiques
        'labels_7j': labels_7j,
        'data_consultations': data_consultations,
        'data_urgences_7j': data_urgences_7j,
        'data_lits': data_lits,
        # Autres
        'services': services,
        'stocks_critiques': stocks_critiques,
        'sang_critique': sang_critique,
        'titre_page': 'Tableau de bord',
        'sous_titre': hopital.nom,
    })


@role_required('DIRECTEUR')
def vue_lits(request):
    """
    Gestion complète des lits avec plan visuel
    """
    hopital = request.user.hopital
    services = Service.objects.filter(hopital=hopital)
    service_actif = request.GET.get('service', '')

    lits = Lit.objects.filter(
        hopital=hopital
    ).select_related('patient').order_by('service', 'numero')

    if service_actif:
        lits = lits.filter(service=service_actif)

    # Stats par service
    stats_services = {}
    for s in services:
        lits_s = Lit.objects.filter(hopital=hopital, service=s.nom)
        stats_services[s.nom] = {
            'total': lits_s.count(),
            'libres': lits_s.filter(statut='LIBRE').count(),
            'occupes': lits_s.filter(statut='OCCUPE').count(),
            'reserves': lits_s.filter(statut='RESERVE').count(),
        }

    # Patients pour modal admission
    from viepluse.patient.models import Patient
    patients = Patient.objects.filter(
        hopital_referent=hopital,
        statut='ACTIF'
    ).order_by('nom')

    # Médecins disponibles
    medecins = CustomUser.objects.filter(
        hopital=hopital,
        role__in=['MEDECIN', 'INFIRMIER'],
        is_active=True
    )

    return render(request, 'hopital/lits.html', {
        'hopital': hopital,
        'lits': lits,
        'services': services,
        'service_actif': service_actif,
        'stats_services': stats_services,
        'patients': patients,
        'medecins': medecins,
        'titre_page': 'Gestion des Lits',
    })


@role_required('DIRECTEUR')
def vue_admettre_patient(request):
    """
    Admettre un patient dans un lit — AJAX
    """
    if request.method == 'POST':
        lit_id = request.POST.get('lit_id')
        patient_id = request.POST.get('patient_id')

        try:
            lit = Lit.objects.get(id=lit_id, hopital=request.user.hopital)
            from viepluse.patient.models import Patient
            patient = Patient.objects.get(id=patient_id)

            lit.patient = patient
            lit.statut = 'OCCUPE'
            lit.date_admission = timezone.now()
            lit.save()

            patient.statut = 'HOSPITALISE'
            patient.save()

            return JsonResponse({
                'success': True,
                'message': f'{patient.nom_complet} admis dans lit {lit.numero}'
            })
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)})

    return JsonResponse({'success': False, 'message': 'Méthode invalide'})


@role_required('DIRECTEUR')
def vue_liberer_lit(request, lit_id):
    """
    Libérer un lit — AJAX
    """
    try:
        lit = Lit.objects.get(id=lit_id, hopital=request.user.hopital)
        if lit.patient:
            lit.patient.statut = 'ACTIF'
            lit.patient.save()
        lit.patient = None
        lit.statut = 'LIBRE'
        lit.date_admission = None
        lit.save()
        return JsonResponse({
            'success': True,
            'message': f'Lit {lit.numero} libéré'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)})


@role_required('DIRECTEUR')
def vue_equipe(request):
    """
    Gestion complète de l'équipe
    """
    hopital = request.user.hopital
    role_filtre = request.GET.get('role', '')
    recherche = request.GET.get('q', '')

    equipe = CustomUser.objects.filter(
        hopital=hopital
    ).exclude(id=request.user.id).order_by('role', 'last_name')

    if role_filtre:
        equipe = equipe.filter(role=role_filtre)
    if recherche:
        equipe = equipe.filter(
            first_name__icontains=recherche
        ) | equipe.filter(last_name__icontains=recherche)

    # Stats
    stats = {
        'total': CustomUser.objects.filter(hopital=hopital).exclude(
            id=request.user.id
        ).count(),
        'medecins': CustomUser.objects.filter(
            hopital=hopital, role='MEDECIN'
        ).count(),
        'infirmiers': CustomUser.objects.filter(
            hopital=hopital, role='INFIRMIER'
        ).count(),
        'ambulanciers': CustomUser.objects.filter(
            hopital=hopital, role='AMBULANCIER'
        ).count(),
        'laborantins': CustomUser.objects.filter(
            hopital=hopital, role='LABORANTIN'
        ).count(),
    }

    ROLES_AUTORISES = [
        ('MEDECIN', 'Médecin'),
        ('INFIRMIER', 'Infirmier'),
        ('AMBULANCIER', 'Ambulancier'),
        ('LABORANTIN', 'Laborantin'),
    ]

    return render(request, 'hopital/equipe.html', {
        'hopital': hopital,
        'equipe': equipe,
        'stats': stats,
        'roles_autorises': ROLES_AUTORISES,
        'role_filtre': role_filtre,
        'titre_page': 'Mon Équipe',
    })


@role_required('DIRECTEUR')
def vue_ajouter_membre(request):
    """
    Créer compte membre de l'équipe
    """
    hopital = request.user.hopital
    ROLES_AUTORISES = [
        ('MEDECIN', 'Médecin'),
        ('INFIRMIER', 'Infirmier'),
        ('AMBULANCIER', 'Ambulancier'),
        ('LABORANTIN', 'Laborantin'),
    ]

    if request.method == 'POST':
        role = request.POST.get('role')
        roles_codes = [r[0] for r in ROLES_AUTORISES]

        if role not in roles_codes:
            messages.error(request, '❌ Rôle non autorisé.')
            return redirect('hopital_ajouter_membre')

        mdp = request.POST.get('password')
        mdp2 = request.POST.get('password2')

        if mdp != mdp2:
            messages.error(request, '❌ Mots de passe différents.')
            return redirect('hopital_ajouter_membre')

        try:
            user = CustomUser.objects.create(
                username=request.POST['username'],
                first_name=request.POST['first_name'],
                last_name=request.POST['last_name'],
                email=request.POST['email'],
                telephone=request.POST.get('telephone', ''),
                role=role,
                hopital=hopital,
                password=make_password(mdp),
                is_active=True,
                is_verified=True,
            )
            from viepluse.accounts.models import Notification
            Notification.objects.create(
                destinataire=user,
                type='INFO',
                titre='Bienvenue dans l\'équipe !',
                message=(
                    f'Votre compte {user.get_role_display()} '
                    f'à {hopital.nom} a été créé.'
                ),
                lien=user.get_dashboard_url()
            )
            messages.success(
                request,
                f'✅ {user.get_role_display()} {user.get_full_name()} '
                f'ajouté à l\'équipe !'
            )
            return redirect('hopital_equipe')
        except Exception as e:
            messages.error(request, f'Erreur : {str(e)}')

    return render(request, 'hopital/ajouter_membre.html', {
        'hopital': hopital,
        'roles_autorises': ROLES_AUTORISES,
        'titre_page': 'Ajouter un membre',
    })


@role_required('DIRECTEUR')
def vue_bloquer_membre(request, user_id):
    hopital = request.user.hopital
    try:
        user = CustomUser.objects.get(id=user_id, hopital=hopital)
        user.is_active = not user.is_active
        user.save()
        action = 'activé' if user.is_active else 'bloqué'
        return JsonResponse({
            'success': True,
            'is_active': user.is_active,
            'message': f'{user.get_full_name()} {action}'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)})


@role_required('DIRECTEUR')
def vue_transferts(request):
    """
    Gestion des transferts patients
    """
    hopital = request.user.hopital
    from viepluse.urgence.models import AppelUrgence
    from viepluse.patient.models import Patient

    # Patients hospitalisés — candidats au transfert
    patients_hospitalises = Patient.objects.filter(
        hopital_referent=hopital,
        statut='HOSPITALISE'
    )

    # Hôpitaux disponibles pour transfert
    autres_hopitaux = Hopital.objects.filter(
        statut='ACTIF'
    ).exclude(id=hopital.id)

    return render(request, 'hopital/transferts.html', {
        'hopital': hopital,
        'patients_hospitalises': patients_hospitalises,
        'autres_hopitaux': autres_hopitaux,
        'titre_page': 'Transferts Patients',
    })


@role_required('DIRECTEUR')
def vue_rapports(request):
    """
    Rapports et statistiques de l'hôpital
    """
    hopital = request.user.hopital
    from viepluse.medecin.models import Consultation
    from viepluse.urgence.models import AppelUrgence
    from viepluse.patient.models import Patient
    from datetime import timedelta

    aujourd_hui = timezone.now().date()
    debut_mois = aujourd_hui.replace(day=1)

    stats_mois = {
        'consultations': Consultation.objects.filter(
            hopital=hopital,
            date__date__gte=debut_mois
        ).count(),
        'urgences': AppelUrgence.objects.filter(
            hopital_destination=hopital,
            date_appel__date__gte=debut_mois
        ).count(),
        'nouveaux_patients': Patient.objects.filter(
            hopital_referent=hopital,
            date_creation__date__gte=debut_mois
        ).count(),
        'taux_occupation': round(
            Lit.objects.filter(
                hopital=hopital, statut='OCCUPE'
            ).count() /
            max(Lit.objects.filter(hopital=hopital).count(), 1) * 100
        ),
    }

    # Données 30 jours
    labels_30j = []
    data_30j = []
    for i in range(29, -1, -1):
        jour = aujourd_hui - timedelta(days=i)
        labels_30j.append(jour.strftime('%d/%m'))
        data_30j.append(
            Consultation.objects.filter(
                hopital=hopital,
                date__date=jour
            ).count()
        )

    return render(request, 'hopital/rapports.html', {
        'hopital': hopital,
        'stats_mois': stats_mois,
        'labels_30j': labels_30j,
        'data_30j': data_30j,
        'titre_page': 'Rapports',
    })


@role_required('DIRECTEUR')
def vue_parametres(request):
    hopital = request.user.hopital
    if request.method == 'POST':
        hopital.telephone = request.POST.get('telephone', hopital.telephone)
        hopital.email = request.POST.get('email', hopital.email)
        hopital.adresse = request.POST.get('adresse', hopital.adresse)
        hopital.save()
        messages.success(request, '✅ Paramètres mis à jour !')
        return redirect('hopital_parametres')

    return render(request, 'hopital/parametres.html', {
        'hopital': hopital,
        'titre_page': 'Paramètres Hôpital',
    })


@role_required('DIRECTEUR')
def vue_urgences_hopital(request):
    """
    Vue urgences du directeur — son hôpital uniquement
    """
    hopital = request.user.hopital
    from viepluse.urgence.models import AppelUrgence
    from datetime import timedelta

    aujourd_hui = timezone.now().date()

    # Filtres
    statut = request.GET.get('statut', '')
    niveau = request.GET.get('niveau', '')

    urgences = AppelUrgence.objects.filter(
        hopital_destination=hopital
    ).order_by('-date_appel')

    if statut:
        urgences = urgences.filter(statut=statut)
    if niveau:
        urgences = urgences.filter(niveau_triage=niveau)

    # Stats
    stats = {
        'total_jour': AppelUrgence.objects.filter(
            hopital_destination=hopital,
            date_appel__date=aujourd_hui
        ).count(),
        'p1': AppelUrgence.objects.filter(
            hopital_destination=hopital,
            date_appel__date=aujourd_hui,
            niveau_triage='P1'
        ).count(),
        'p2': AppelUrgence.objects.filter(
            hopital_destination=hopital,
            date_appel__date=aujourd_hui,
            niveau_triage='P2'
        ).count(),
        'termines': AppelUrgence.objects.filter(
            hopital_destination=hopital,
            date_appel__date=aujourd_hui,
            statut='TERMINE'
        ).count(),
    }

    # Graphique 7 jours
    labels_7j = []
    data_7j = []
    for i in range(6, -1, -1):
        jour = aujourd_hui - timedelta(days=i)
        labels_7j.append(jour.strftime('%d/%m'))
        data_7j.append(
            AppelUrgence.objects.filter(
                hopital_destination=hopital,
                date_appel__date=jour
            ).count()
        )

    return render(request, 'hopital/urgences.html', {
        'hopital': hopital,
        'urgences': urgences[:50],
        'stats': stats,
        'labels_7j': labels_7j,
        'data_7j': data_7j,
        'filtres': {'statut': statut, 'niveau': niveau},
        'titre_page': 'Urgences',
    })


@role_required('DIRECTEUR')
def vue_ambulances(request):
    """
    Gestion des ambulances de l'hôpital
    """
    hopital = request.user.hopital
    from viepluse.ambulancier.models import Ambulance

    ambulances = Ambulance.objects.filter(
        hopital=hopital
    ).select_related('conducteur')

    stats = {
        'total': ambulances.count(),
        'disponibles': ambulances.filter(statut='DISPONIBLE').count(),
        'en_mission': ambulances.filter(statut='EN_MISSION').count(),
        'maintenance': ambulances.filter(statut='MAINTENANCE').count(),
    }

    # Conducteurs disponibles
    conducteurs = CustomUser.objects.filter(
        hopital=hopital,
        role='AMBULANCIER',
        is_active=True
    )

    # Conférences actives ou à venir pour ce directeur
    from viepluse.administration.models import VideoConference
    conferences_actives = VideoConference.objects.filter(
        statut__in=['PLANIFIEE', 'EN_COURS'],
        date_debut__gte=timezone.now() - timedelta(hours=2) # Conférences ayant commencé il y a moins de 2h ou à venir
    ).filter(
        models.Q(tous_directeurs=True) |
        models.Q(hopitaux_invites=hopital)
    ).distinct().order_by('date_debut')

    return render(request, 'hopital/ambulances.html', {
        'hopital': hopital,
        'ambulances': ambulances,
        'stats': stats,
        'conducteurs': conducteurs,
        'conferences_actives': conferences_actives, # Ajouté au contexte
        'titre_page': 'Ambulances',
    })    

@role_required('DIRECTEUR')
def vue_conferences_directeur(request):
    """
    Le directeur voit:
    - Toutes les conférences pour tous les utilisateurs
    - Les conférences de son hôpital
    """
    from viepluse.administration.models import VideoConference
    from django.utils import timezone
    from django.db.models import Q

    # Conférences pour tout le monde (tous_directeurs=True)
    # OU conférences de l'hôpital du directeur
    conferences = VideoConference.objects.filter(
        Q(tous_directeurs=True) | Q(hopitaux_invites=request.user.hopital),
        statut__in=['PLANIFIEE', 'EN_COURS']
    ).distinct().order_by('date_debut')

    conferences_terminees = VideoConference.objects.filter(
        Q(tous_directeurs=True) | Q(hopitaux_invites=request.user.hopital),
        statut='TERMINEE'
    ).distinct().order_by('-date_debut')[:5]

    return render(request, 'hopital/conferences.html', {
        'conferences': conferences,
        'conferences_terminees': conferences_terminees,
        'titre_page': 'Vidéo Conférences',
        'sous_titre': 'Conférences accessibles',
    })


@role_required('DIRECTEUR')
def vue_creer_conference_directeur(request):
    """
    Créer une vidéo conférence en tant que directeur
    Peut notifier tous les utilisateurs ou seulement ceux de son hôpital
    """
    from viepluse.administration.models import VideoConference
    from viepluse.administration.models import LogAudit
    
    if request.method == 'POST':
        try:
            portee = request.POST.get('portee', 'plateforme')  # plateforme ou hopital
            
            conf = VideoConference.objects.create(
                titre=request.POST['titre'],
                description=request.POST.get('description', ''),
                organisateur=request.user,
                date_debut=request.POST['date_debut'],
                duree_minutes=int(request.POST.get('duree', 60)),
                tous_directeurs=portee == 'plateforme',  # True si pour tous
            )

            # Ajouter l'hôpital à hopitaux_invites si c'est une conf locale
            if portee == 'hopital':
                conf.hopitaux_invites.add(request.user.hopital)
                conf.notifier_hopital(request.user.hopital)
                msg_notif = f'✅ Conférence créée pour {request.user.hopital.nom} !'
            else:
                conf.notifier_tous_utilisateurs()
                msg_notif = f'✅ Conférence créée ! Tous les utilisateurs ont été notifiés.'

            LogAudit.enregistrer(
                request.user, 'CREATE', 'conference',
                f'Conférence créée par directeur : {conf.titre} (portée: {portee})', request
            )
            messages.success(request, msg_notif)
        except Exception as e:
            messages.error(request, f'Erreur : {str(e)}')

    return redirect('hopital_conferences')

    
@role_required('DIRECTEUR')
def vue_ajouter_ambulance(request):
    """
    Ajouter une ambulance à la flotte
    """
    if request.method == 'POST':
        from viepluse.ambulancier.models import Ambulance
        try:
            amb = Ambulance.objects.create(
                immatriculation=request.POST['immatriculation'],
                type=request.POST['type'],
                hopital=request.user.hopital,
                statut='DISPONIBLE',
            )
            conducteur_id = request.POST.get('conducteur_id')
            if conducteur_id:
                amb.conducteur = CustomUser.objects.get(
                    id=conducteur_id
                )
                amb.save()

            messages.success(
                request,
                f'✅ Ambulance {amb.immatriculation} ajoutée !'
            )
        except Exception as e:
            messages.error(request, f'Erreur : {str(e)}')

    return redirect('hopital_ambulances')    