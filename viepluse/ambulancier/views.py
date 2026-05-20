from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.utils import timezone
from django.contrib import messages
from viepluse.accounts.decorators import role_required
from viepluse.ambulancier.models import Ambulance
from viepluse.hopital.models import Hopital
from .models import AppelUrgence


@role_required('ADMIN', 'DIRECTEUR')
def vue_centrale(request):
    """
    Écran principal de la centrale d'urgence
    """
    # Appels actifs
    appels_actifs = AppelUrgence.objects.filter(
        statut__in=['RECU', 'DISPATCHE', 'EN_COURS']
    ).order_by('niveau_triage', '-date_appel')

    # Ambulances disponibles
    ambulances = Ambulance.objects.all().select_related(
        'hopital', 'conducteur'
    )

    # Hôpitaux disponibles
    hopitaux = Hopital.objects.filter(
        statut='ACTIF'
    )

    # Stats du jour
    aujourd_hui = timezone.now().date()
    stats = {
        'total_jour': AppelUrgence.objects.filter(
            date_appel__date=aujourd_hui
        ).count(),
        'p1': AppelUrgence.objects.filter(
            date_appel__date=aujourd_hui,
            niveau_triage='P1'
        ).count(),
        'p2': AppelUrgence.objects.filter(
            date_appel__date=aujourd_hui,
            niveau_triage='P2'
        ).count(),
        'p3': AppelUrgence.objects.filter(
            date_appel__date=aujourd_hui,
            niveau_triage='P3'
        ).count(),
        'termines': AppelUrgence.objects.filter(
            date_appel__date=aujourd_hui,
            statut='TERMINE'
        ).count(),
        'ambulances_dispo': ambulances.filter(
            statut='DISPONIBLE'
        ).count(),
    }

    return render(request, 'urgence/centrale.html', {
        'appels_actifs': appels_actifs,
        'ambulances': ambulances,
        'hopitaux': hopitaux,
        'stats': stats,
        'titre_page': 'Centrale d\'Urgence',
    })


@role_required('ADMIN', 'DIRECTEUR')
def vue_nouvel_appel(request):
    """
    Enregistrer un nouvel appel d'urgence
    """
    if request.method == 'POST':
        appel = AppelUrgence.objects.create(
            appelant_nom=request.POST.get('appelant_nom', ''),
            telephone=request.POST.get('telephone'),
            localisation_texte=request.POST.get('localisation'),
            type_urgence=request.POST.get('type_urgence', 'AUTRE'),
            description=request.POST.get('description', ''),
            niveau_triage=request.POST.get('niveau_triage', 'P2'),
            operateur=request.user,
            gps_lat=request.POST.get('gps_lat') or None,
            gps_lng=request.POST.get('gps_lng') or None,
        )
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'appel_id': appel.id,
                'message': f'Appel #{appel.id} enregistré'
            })
        messages.success(request, f'Appel #{appel.id} enregistré !')
    return vue_centrale(request)


@role_required('ADMIN', 'DIRECTEUR')
def vue_dispatch(request):
    """
    Dispatcher une ambulance sur un appel — AJAX
    """
    if request.method == 'POST':
        appel_id = request.POST.get('appel_id')
        ambulance_id = request.POST.get('ambulance_id')
        hopital_id = request.POST.get('hopital_id')

        try:
            appel = AppelUrgence.objects.get(id=appel_id)
            ambulance = Ambulance.objects.get(id=ambulance_id)

            # Assigner ambulance
            appel.ambulance_assignee = ambulance
            appel.statut = 'DISPATCHE'
            appel.date_dispatch = timezone.now()

            if hopital_id:
                appel.hopital_destination = Hopital.objects.get(
                    id=hopital_id
                )

            appel.save()

            # Mettre ambulance en mission
            ambulance.statut = 'EN_MISSION'
            ambulance.save()

            return JsonResponse({
                'success': True,
                'message': (
                    f'Ambulance {ambulance.immatriculation} '
                    f'dispatchée sur appel #{appel.id}'
                )
            })
        except Exception as e:
            return JsonResponse({
                'success': False,
                'message': str(e)
            })

    return JsonResponse({'success': False, 'message': 'Méthode non autorisée'})


@role_required('ADMIN', 'DIRECTEUR')
def vue_historique(request):
    """
    Historique complet des interventions
    """
    # Filtres
    niveau = request.GET.get('niveau', '')
    statut = request.GET.get('statut', '')
    date_debut = request.GET.get('date_debut', '')

    appels = AppelUrgence.objects.all().select_related(
        'ambulance_assignee', 'hopital_destination', 'operateur'
    )

    if niveau:
        appels = appels.filter(niveau_triage=niveau)
    if statut:
        appels = appels.filter(statut=statut)
    if date_debut:
        appels = appels.filter(date_appel__date__gte=date_debut)

    return render(request, 'urgence/historique.html', {
        'appels': appels[:100],
        'titre_page': 'Historique Urgences',
        'filtres': {
            'niveau': niveau,
            'statut': statut,
            'date_debut': date_debut,
        }
    })


@role_required('ADMIN', 'DIRECTEUR')
def vue_statistiques(request):
    """
    Statistiques et analytics des urgences
    """
    from datetime import date, timedelta
    aujourd_hui = date.today()

    # Stats 7 derniers jours
    stats_7j = []
    for i in range(6, -1, -1):
        jour = aujourd_hui - timedelta(days=i)
        nb = AppelUrgence.objects.filter(
            date_appel__date=jour
        ).count()
        stats_7j.append({
            'jour': jour.strftime('%d/%m'),
            'nb': nb
        })

    # Répartition par type
    types_stats = {}
    for type_code, type_label in AppelUrgence.TYPES_URGENCE:
        types_stats[type_label] = AppelUrgence.objects.filter(
            type_urgence=type_code
        ).count()

    return render(request, 'urgence/stats.html', {
        'stats_7j': stats_7j,
        'types_stats': types_stats,
        'titre_page': 'Statistiques Urgences',
    })


def api_appels_live(request):
    """
    API JSON — appels en cours pour mise à jour temps réel
    """
    appels = AppelUrgence.objects.filter(
        statut__in=['RECU', 'DISPATCHE', 'EN_COURS']
    ).values(
        'id', 'niveau_triage', 'type_urgence',
        'telephone', 'localisation_texte',
        'statut', 'date_appel'
    )
    return JsonResponse({'appels': list(appels)})