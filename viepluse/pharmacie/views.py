from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from viepluse.accounts.decorators import role_required
from .models import Medicament, StockMedicament, CommandeMedicament, MouvementStock


@role_required('DIRECTEUR', 'MEDECIN', 'INFIRMIER')
def vue_inventaire(request):
    """
    Inventaire complet de la pharmacie
    """
    hopital = request.user.hopital
    recherche = request.GET.get('q', '')
    categorie = request.GET.get('categorie', '')
    alerte = request.GET.get('alerte', '')

    stocks = StockMedicament.objects.filter(
        hopital=hopital
    ).select_related('medicament').order_by(
        'alerte_active', 'medicament__nom_dci'
    )

    if recherche:
        stocks = stocks.filter(
            medicament__nom_dci__icontains=recherche
        ) | stocks.filter(
            medicament__nom_commercial__icontains=recherche
        )

    if categorie:
        stocks = stocks.filter(
            medicament__categorie=categorie
        )

    if alerte == 'critique':
        stocks = stocks.filter(alerte_active=True)

    # Stats
    stats = {
        'total_references': stocks.count(),
        'alertes_critiques': stocks.filter(
            alerte_active=True
        ).count(),
        'ruptures': stocks.filter(quantite=0).count(),
        'commandes_en_cours': CommandeMedicament.objects.filter(
            hopital=hopital,
            statut__in=['EN_ATTENTE', 'CONFIRMEE', 'EN_LIVRAISON']
        ).count(),
    }

    return render(request, 'pharmacie/inventaire.html', {
        'hopital': hopital,
        'stocks': stocks,
        'stats': stats,
        'categories': Medicament.CATEGORIES,
        'filtres': {
            'q': recherche,
            'categorie': categorie,
            'alerte': alerte,
        },
        'titre_page': 'Pharmacie — Inventaire',
    })


@role_required('DIRECTEUR')
def vue_ajouter_stock(request):
    """
    Ajouter un médicament au stock
    """
    hopital = request.user.hopital

    if request.method == 'POST':
        try:
            # Créer ou récupérer le médicament
            medicament, created = Medicament.objects.get_or_create(
                nom_dci=request.POST['nom_dci'],
                defaults={
                    'nom_commercial': request.POST.get('nom_commercial', ''),
                    'categorie': request.POST.get('categorie', 'AUTRE'),
                    'unite': request.POST.get('unite', 'comprimé'),
                }
            )

            # Créer ou mettre à jour le stock
            stock, stock_created = StockMedicament.objects.get_or_create(
                medicament=medicament,
                hopital=hopital,
                defaults={
                    'quantite': int(request.POST.get('quantite', 0)),
                    'seuil_minimum': int(
                        request.POST.get('seuil_minimum', 10)
                    ),
                }
            )

            if not stock_created:
                ancienne_qte = stock.quantite
                stock.quantite += int(request.POST.get('quantite', 0))
                stock.save()

                # Enregistrer mouvement
                MouvementStock.objects.create(
                    stock=stock,
                    type_mouvement='ENTREE',
                    quantite=int(request.POST.get('quantite', 0)),
                    quantite_avant=ancienne_qte,
                    quantite_apres=stock.quantite,
                    motif='Réapprovisionnement manuel',
                    effectue_par=request.user
                )

            messages.success(
                request,
                f'✅ Stock de {medicament.nom_dci} mis à jour !'
            )
        except Exception as e:
            messages.error(request, f'Erreur : {str(e)}')

    return redirect('pharmacie_inventaire')


@role_required('DIRECTEUR')
def vue_modifier_stock(request, stock_id):
    """
    Modifier quantité d'un stock — AJAX
    """
    stock = get_object_or_404(
        StockMedicament, id=stock_id, hopital=request.user.hopital
    )

    if request.method == 'POST':
        import json
        data = json.loads(request.body)
        action = data.get('action')
        quantite = int(data.get('quantite', 0))
        ancienne_qte = stock.quantite

        if action == 'ajouter':
            stock.quantite += quantite
            type_mvt = 'ENTREE'
            motif = 'Ajout manuel'
        elif action == 'retirer':
            stock.quantite = max(0, stock.quantite - quantite)
            type_mvt = 'SORTIE'
            motif = 'Sortie manuelle'
        elif action == 'ajuster':
            stock.quantite = quantite
            type_mvt = 'AJUSTEMENT'
            motif = 'Ajustement inventaire'
        else:
            return JsonResponse({
                'success': False,
                'message': 'Action invalide'
            })

        stock.seuil_minimum = int(
            data.get('seuil_minimum', stock.seuil_minimum)
        )
        stock.save()

        MouvementStock.objects.create(
            stock=stock,
            type_mouvement=type_mvt,
            quantite=abs(stock.quantite - ancienne_qte),
            quantite_avant=ancienne_qte,
            quantite_apres=stock.quantite,
            motif=motif,
            effectue_par=request.user
        )

        return JsonResponse({
            'success': True,
            'nouvelle_quantite': stock.quantite,
            'alerte': stock.alerte_active,
            'message': f'Stock mis à jour : {stock.quantite} {stock.medicament.unite}(s)'
        })

    return JsonResponse({'success': False})


@role_required('DIRECTEUR')
def vue_commandes(request):
    """
    Gestion des commandes
    """
    hopital = request.user.hopital
    commandes = CommandeMedicament.objects.filter(
        hopital=hopital
    ).select_related('medicament', 'commande_par')

    stocks_critiques = StockMedicament.objects.filter(
        hopital=hopital,
        alerte_active=True
    ).select_related('medicament')

    return render(request, 'pharmacie/commandes.html', {
        'hopital': hopital,
        'commandes': commandes,
        'stocks_critiques': stocks_critiques,
        'titre_page': 'Commandes Médicaments',
    })


@role_required('DIRECTEUR')
def vue_creer_commande(request):
    """
    Créer une commande de médicaments
    """
    if request.method == 'POST':
        hopital = request.user.hopital
        try:
            stock = StockMedicament.objects.get(
                id=request.POST['stock_id'],
                hopital=hopital
            )
            CommandeMedicament.objects.create(
                medicament=stock.medicament,
                hopital=hopital,
                quantite_commandee=int(
                    request.POST['quantite_commandee']
                ),
                fournisseur=request.POST.get('fournisseur', ''),
                date_livraison_prevue=request.POST.get(
                    'date_livraison'
                ) or None,
                notes=request.POST.get('notes', ''),
                commande_par=request.user,
            )
            messages.success(
                request,
                f'✅ Commande créée pour {stock.medicament.nom_dci} !'
            )
        except Exception as e:
            messages.error(request, f'Erreur : {str(e)}')

    return redirect('pharmacie_commandes')


@role_required('DIRECTEUR')
def vue_reception_commande(request, commande_id):
    """
    Réceptionner une livraison — AJAX
    """
    commande = get_object_or_404(
        CommandeMedicament,
        id=commande_id,
        hopital=request.user.hopital
    )

    if request.method == 'POST':
        try:
            stock, _ = StockMedicament.objects.get_or_create(
                medicament=commande.medicament,
                hopital=request.user.hopital,
                defaults={'quantite': 0, 'seuil_minimum': 10}
            )

            ancienne_qte = stock.quantite
            stock.quantite += commande.quantite_commandee
            stock.save()

            MouvementStock.objects.create(
                stock=stock,
                type_mouvement='ENTREE',
                quantite=commande.quantite_commandee,
                quantite_avant=ancienne_qte,
                quantite_apres=stock.quantite,
                motif=f'Réception commande #{commande.id}',
                effectue_par=request.user
            )

            commande.statut = 'LIVREE'
            commande.save()

            return JsonResponse({
                'success': True,
                'message': (
                    f'Commande reçue ! Stock mis à jour : '
                    f'{stock.quantite} {stock.medicament.unite}(s)'
                )
            })
        except Exception as e:
            return JsonResponse({
                'success': False,
                'message': str(e)
            })

    return JsonResponse({'success': False})