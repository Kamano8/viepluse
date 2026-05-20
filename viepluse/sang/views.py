from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import JsonResponse
from viepluse.accounts.decorators import role_required
from .models import StockSang, DonneurSang, DonSang, DemandeUrgenceSang
from viepluse.hopital.models import Hopital


def vue_carte_sang(request):
    """
    Carte publique des stocks de sang
    """
    stocks = StockSang.objects.select_related('hopital').all()
    hopitaux_avec_sang = Hopital.objects.filter(
        statut='ACTIF',
        stocks_sang__isnull=False
    ).distinct()

    return render(request, 'sang/carte.html', {
        'stocks': stocks,
        'hopitaux': hopitaux_avec_sang,
    })


def vue_inscription_donneur(request):
    """
    Inscription donneur de sang (public)
    """
    if request.method == 'POST':
        try:
            DonneurSang.objects.create(
                nom=request.POST['nom'],
                telephone=request.POST['telephone'],
                groupe_sanguin=request.POST['groupe_sanguin'],
                ville=request.POST.get('ville', 'Conakry'),
            )
            messages.success(
                request,
                '✅ Inscription confirmée ! '
                'Nous vous contacterons lors des collectes.'
            )
        except Exception as e:
            messages.error(request, f'Erreur : {str(e)}')
        return redirect('sang_donner')

    return render(request, 'sang/donner.html')


@role_required('DIRECTEUR', 'INFIRMIER')
def vue_gestion_stock(request):
    """
    Gestion des stocks de sang de l'hôpital
    """
    hopital = request.user.hopital

    # Créer les stocks manquants pour tous les groupes
    groupes = ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-']
    for groupe in groupes:
        StockSang.objects.get_or_create(
            hopital=hopital,
            groupe_sanguin=groupe,
            defaults={'quantite_poches': 0, 'seuil_critique': 5}
        )

    stocks = StockSang.objects.filter(
        hopital=hopital
    ).order_by('groupe_sanguin')

    donneurs = DonneurSang.objects.filter(
        hopital_inscription=hopital
    ).order_by('-date_inscription')[:10]

    dons_recents = DonSang.objects.filter(
        hopital=hopital
    ).select_related('donneur').order_by('-date_don')[:10]

    demandes_urgentes = DemandeUrgenceSang.objects.filter(
        statut='ACTIVE'
    ).exclude(hopital=hopital)

    stats = {
        'total_poches': sum(s.quantite_poches for s in stocks),
        'groupes_critiques': sum(
            1 for s in stocks if s.est_critique
        ),
        'total_donneurs': DonneurSang.objects.filter(
            hopital_inscription=hopital
        ).count(),
        'dons_mois': DonSang.objects.filter(
            hopital=hopital
        ).count(),
    }

    return render(request, 'sang/gestion.html', {
        'hopital': hopital,
        'stocks': stocks,
        'donneurs': donneurs,
        'dons_recents': dons_recents,
        'demandes_urgentes': demandes_urgentes,
        'stats': stats,
        'groupes_sanguins': groupes,
        'titre_page': 'Banque de Sang',
    })


@role_required('DIRECTEUR', 'INFIRMIER')
def vue_modifier_stock_sang(request):
    """
    Modifier stock d'un groupe sanguin — AJAX
    """
    if request.method == 'POST':
        import json
        data = json.loads(request.body)
        groupe = data.get('groupe')
        action = data.get('action')
        quantite = int(data.get('quantite', 0))

        try:
            stock = StockSang.objects.get(
                hopital=request.user.hopital,
                groupe_sanguin=groupe
            )

            if action == 'ajouter':
                stock.quantite_poches += quantite
            elif action == 'retirer':
                stock.quantite_poches = max(
                    0, stock.quantite_poches - quantite
                )
            elif action == 'ajuster':
                stock.quantite_poches = quantite

            stock.save()

            return JsonResponse({
                'success': True,
                'nouvelle_quantite': stock.quantite_poches,
                'est_critique': stock.est_critique,
                'statut': stock.statut,
                'message': (
                    f'{groupe} : {stock.quantite_poches} poches'
                )
            })
        except Exception as e:
            return JsonResponse({
                'success': False,
                'message': str(e)
            })

    return JsonResponse({'success': False})


@role_required('DIRECTEUR')
def vue_urgence_sang(request):
    """
    Lancer une alerte urgence sang
    """
    if request.method == 'POST':
        try:
            DemandeUrgenceSang.objects.create(
                hopital=request.user.hopital,
                groupe_sanguin=request.POST['groupe_sanguin'],
                quantite_poches_requises=int(
                    request.POST.get('quantite', 1)
                ),
                motif=request.POST['motif'],
            )
            messages.success(
                request,
                '🚨 Alerte urgence sang envoyée au réseau !'
            )
        except Exception as e:
            messages.error(request, f'Erreur : {str(e)}')

    return redirect('sang_gestion')


@role_required('DIRECTEUR', 'INFIRMIER')
def vue_enregistrer_don(request):
    """
    Enregistrer un don de sang
    """
    if request.method == 'POST':
        hopital = request.user.hopital
        try:
            donneur_id = request.POST.get('donneur_id')
            groupe = request.POST['groupe_sanguin']

            if donneur_id:
                donneur = DonneurSang.objects.get(id=donneur_id)
            else:
                donneur = DonneurSang.objects.create(
                    nom=request.POST['nom_donneur'],
                    telephone=request.POST['tel_donneur'],
                    groupe_sanguin=groupe,
                    ville=request.POST.get('ville', 'Conakry'),
                    hopital_inscription=hopital,
                )

            DonSang.objects.create(
                donneur=donneur,
                hopital=hopital,
                groupe_sanguin=groupe,
                volume_ml=int(request.POST.get('volume', 450)),
                collecte_par=request.user,
                statut='EN_ATTENTE',
            )

            # Mettre à jour dernière donation
            from datetime import date
            donneur.derniere_donation = date.today()
            donneur.save()

            # Ajouter au stock si validé
            stock, _ = StockSang.objects.get_or_create(
                hopital=hopital,
                groupe_sanguin=groupe,
                defaults={'quantite_poches': 0}
            )
            stock.quantite_poches += 1
            stock.save()

            messages.success(
                request,
                f'✅ Don de sang {groupe} enregistré !'
            )
        except Exception as e:
            messages.error(request, f'Erreur : {str(e)}')

    return redirect('sang_gestion')