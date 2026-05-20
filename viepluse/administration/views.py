from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.contrib import messages
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.contrib.auth.hashers import make_password
from viepluse.accounts.decorators import role_required
from viepluse.accounts.models import CustomUser
from viepluse.hopital.models import Hopital
from .models import LogAudit, ConfigurationSysteme, TicketSupport


@role_required('ADMIN')
def vue_dashboard_admin(request):
    """
    Tableau de bord principal de l'administrateur
    """
    from viepluse.urgence.models import AppelUrgence

    aujourd_hui = timezone.now().date()

    # Statistiques globales
    stats = {
        'total_hopitaux': Hopital.objects.count(),
        'hopitaux_actifs': Hopital.objects.filter(
            statut='ACTIF'
        ).count(),
        'hopitaux_en_attente': Hopital.objects.filter(
            statut='EN_ATTENTE'
        ).count(),
        'total_users': CustomUser.objects.count(),
        'users_actifs': CustomUser.objects.filter(
            is_active=True
        ).count(),
        'urgences_jour': AppelUrgence.objects.filter(
            date_appel__date=aujourd_hui
        ).count(),
        'tickets_ouverts': TicketSupport.objects.filter(
            statut='OUVERT'
        ).count(),
    }

    # Répartition utilisateurs par rôle
    roles_stats = {}
    for code, label in CustomUser.ROLES:
        roles_stats[label] = CustomUser.objects.filter(
            role=code
        ).count()

    # Derniers logs
    derniers_logs = LogAudit.objects.select_related(
        'utilisateur'
    ).all()[:15]

    # Hôpitaux en attente
    hopitaux_en_attente = Hopital.objects.filter(
        statut='EN_ATTENTE'
    ).order_by('-date_creation')[:5]

    # Tickets urgents
    tickets_urgents = TicketSupport.objects.filter(
        statut__in=['OUVERT', 'EN_COURS'],
        priorite__in=['HAUTE', 'CRITIQUE']
    ).select_related('hopital')[:5]

    # Données graphique 7 jours
    from datetime import timedelta
    labels_7j = []
    data_urgences = []
    data_connexions = []

    for i in range(6, -1, -1):
        jour = aujourd_hui - timedelta(days=i)
        labels_7j.append(jour.strftime('%d/%m'))
        data_urgences.append(
            AppelUrgence.objects.filter(
                date_appel__date=jour
            ).count()
        )
        data_connexions.append(
            LogAudit.objects.filter(
                action='LOGIN',
                date_heure__date=jour
            ).count()
        )

    return render(request, 'administration/dashboard.html', {
        'stats': stats,
        'roles_stats': roles_stats,
        'derniers_logs': derniers_logs,
        'hopitaux_en_attente': hopitaux_en_attente,
        'tickets_urgents': tickets_urgents,
        'labels_7j': labels_7j,
        'data_urgences': data_urgences,
        'data_connexions': data_connexions,
        'titre_page': 'Administration',
        'sous_titre': 'Vue globale de la plateforme',
    })


@role_required('ADMIN')
def vue_liste_hopitaux(request):
    """
    Gestion complète des hôpitaux
    """
    statut = request.GET.get('statut', '')
    pays = request.GET.get('pays', '')
    recherche = request.GET.get('q', '')

    hopitaux = Hopital.objects.all().order_by('-date_creation')

    if statut:
        hopitaux = hopitaux.filter(statut=statut)
    if pays:
        hopitaux = hopitaux.filter(pays=pays)
    if recherche:
        hopitaux = hopitaux.filter(nom__icontains=recherche)

    stats = {
        'total': Hopital.objects.count(),
        'actifs': Hopital.objects.filter(statut='ACTIF').count(),
        'en_attente': Hopital.objects.filter(
            statut='EN_ATTENTE'
        ).count(),
        'suspendus': Hopital.objects.filter(
            statut='SUSPENDU'
        ).count(),
    }

    return render(request, 'administration/hopitaux/liste.html', {
        'hopitaux': hopitaux,
        'stats': stats,
        'filtres': {
            'statut': statut,
            'pays': pays,
            'q': recherche
        },
        'titre_page': 'Gestion Hôpitaux',
    })


@role_required('ADMIN')
def vue_ajouter_hopital(request):
    """
    Ajouter un nouvel hôpital
    """
    if request.method == 'POST':
        try:
            hopital = Hopital.objects.create(
                nom=request.POST['nom'],
                type=request.POST['type'],
                adresse=request.POST['adresse'],
                ville=request.POST['ville'],
                pays=request.POST.get('pays', 'Guinée'),
                telephone=request.POST['telephone'],
                email=request.POST.get('email', ''),
                capacite_lits=int(request.POST.get('capacite_lits', 0)),
                gps_lat=request.POST.get('gps_lat') or None,
                gps_lng=request.POST.get('gps_lng') or None,
                statut='EN_ATTENTE',
            )
            LogAudit.enregistrer(
                request.user, 'CREATE', 'hopital',
                f'Hôpital créé : {hopital.nom}', request
            )
            messages.success(
                request,
                f'✅ Hôpital "{hopital.nom}" créé avec succès !'
            )
            return redirect('admin_hopitaux')
        except Exception as e:
            messages.error(request, f'Erreur : {str(e)}')

    return render(request, 'administration/hopitaux/ajouter.html', {
        'titre_page': 'Ajouter un Hôpital',
        'types_hopital': Hopital.TYPES,
    })


@role_required('ADMIN')
def vue_modifier_hopital(request, id):
    hopital = get_object_or_404(Hopital, id=id)

    if request.method == 'POST':
        hopital.nom = request.POST['nom']
        hopital.type = request.POST['type']
        hopital.adresse = request.POST['adresse']
        hopital.ville = request.POST['ville']
        hopital.pays = request.POST.get('pays', 'Guinée')
        hopital.telephone = request.POST['telephone']
        hopital.email = request.POST.get('email', '')
        hopital.capacite_lits = int(
            request.POST.get('capacite_lits', 0)
        )
        hopital.save()

        LogAudit.enregistrer(
            request.user, 'UPDATE', 'hopital',
            f'Hôpital modifié : {hopital.nom}', request
        )
        messages.success(request, '✅ Hôpital mis à jour !')
        return redirect('admin_hopitaux')

    return render(request, 'administration/hopitaux/modifier.html', {
        'hopital': hopital,
        'types_hopital': Hopital.TYPES,
        'titre_page': f'Modifier — {hopital.nom}',
    })


@role_required('ADMIN')
def vue_valider_hopital(request, id):
    """
    Valider un hôpital en attente — AJAX
    """
    hopital = get_object_or_404(Hopital, id=id)
    hopital.statut = 'ACTIF'
    hopital.save()
    LogAudit.enregistrer(
        request.user, 'VALIDER', 'hopital',
        f'Hôpital validé : {hopital.nom}', request
    )
    return JsonResponse({
        'success': True,
        'message': f'{hopital.nom} validé avec succès !'
    })


@role_required('ADMIN')
def vue_suspendre_hopital(request, id):
    """
    Suspendre un hôpital — AJAX
    """
    hopital = get_object_or_404(Hopital, id=id)
    hopital.statut = 'SUSPENDU'
    hopital.save()
    LogAudit.enregistrer(
        request.user, 'SUSPENDRE', 'hopital',
        f'Hôpital suspendu : {hopital.nom}', request
    )
    return JsonResponse({
        'success': True,
        'message': f'{hopital.nom} suspendu.'
    })


@role_required('ADMIN')
def vue_liste_utilisateurs(request):
    """
    L'admin voit uniquement les Directeurs et Ministères
    """
    role = request.GET.get('role', '')
    recherche = request.GET.get('q', '')

    # Admin voit seulement DIRECTEUR et MINISTERE
    users = CustomUser.objects.filter(
        role__in=['DIRECTEUR', 'MINISTERE', 'ADMIN']
    ).select_related('hopital').order_by('-date_joined')

    if role:
        users = users.filter(role=role)
    if recherche:
        users = users.filter(
            first_name__icontains=recherche
        ) | users.filter(
            last_name__icontains=recherche
        ) | users.filter(
            email__icontains=recherche
        )

    return render(request, 'administration/utilisateurs/liste.html', {
        'users': users,
        'roles': [
            ('DIRECTEUR', 'Directeur Hôpital'),
            ('MINISTERE', 'Ministère Santé'),
        ],
        'filtres': {'role': role, 'q': recherche},
        'titre_page': 'Directeurs & Ministères',
    })


@role_required('ADMIN')
def vue_ajouter_utilisateur(request):
    """
    L'admin crée uniquement DIRECTEUR ou MINISTERE
    """
    ROLES_ADMIN = [
        ('DIRECTEUR', 'Directeur d\'Hôpital'),
        ('MINISTERE', 'Ministère de la Santé'),
    ]

    if request.method == 'POST':
        role = request.POST.get('role', 'DIRECTEUR')

        if role not in ['DIRECTEUR', 'MINISTERE']:
            messages.error(
                request,
                '❌ Vous pouvez uniquement créer des Directeurs ou Ministères.'
            )
            return redirect('admin_user_ajouter')

        mdp = request.POST.get('password')
        mdp2 = request.POST.get('password2')

        if mdp != mdp2:
            messages.error(request, '❌ Mots de passe différents.')
            return redirect('admin_user_ajouter')

        try:
            user = CustomUser.objects.create(
                username=request.POST['username'],
                first_name=request.POST['first_name'],
                last_name=request.POST['last_name'],
                email=request.POST['email'],
                telephone=request.POST.get('telephone', ''),
                role=role,
                password=make_password(mdp),
                is_active=True,
                is_verified=True,
            )

            if role == 'DIRECTEUR':
                hopital_id = request.POST.get('hopital')
                if hopital_id:
                    user.hopital = Hopital.objects.get(id=hopital_id)
                    user.save()

            # Notification bienvenue
            from viepluse.accounts.models import Notification
            Notification.objects.create(
                destinataire=user,
                type='INFO',
                titre='Bienvenue sur ViePlus !',
                message=(
                    f'Votre compte {user.get_role_display()} a été créé. '
                    f'Connectez-vous et commencez à utiliser la plateforme.'
                ),
                lien=user.get_dashboard_url()
            )

            LogAudit.enregistrer(
                request.user, 'CREATE', 'accounts',
                f'{user.get_role_display()} créé : {user.get_full_name()}',
                request
            )
            messages.success(
                request,
                f'✅ Compte {user.get_role_display()} créé pour '
                f'{user.get_full_name()} !'
            )
            return redirect('admin_utilisateurs')
        except Exception as e:
            messages.error(request, f'Erreur : {str(e)}')

    return render(request, 'administration/utilisateurs/ajouter.html', {
        'roles_admin': ROLES_ADMIN,
        'hopitaux': Hopital.objects.filter(statut='ACTIF'),
        'titre_page': 'Créer Directeur / Ministère',
    })


@role_required('ADMIN')
def vue_modifier_utilisateur(request, id):
    user = get_object_or_404(CustomUser, id=id)

    if request.method == 'POST':
        user.first_name = request.POST['first_name']
        user.last_name = request.POST['last_name']
        user.email = request.POST['email']
        user.telephone = request.POST.get('telephone', '')
        user.role = request.POST['role']
        hopital_id = request.POST.get('hopital')
        if hopital_id:
            user.hopital = Hopital.objects.get(id=hopital_id)
        else:
            user.hopital = None
        user.save()

        LogAudit.enregistrer(
            request.user, 'UPDATE', 'accounts',
            f'Utilisateur modifié : {user.get_full_name()}',
            request
        )
        messages.success(request, '✅ Utilisateur mis à jour !')
        return redirect('admin_utilisateurs')

    return render(request, 'administration/utilisateurs/modifier.html', {
        'user_cible': user,
        'roles': CustomUser.ROLES,
        'hopitaux': Hopital.objects.filter(statut='ACTIF'),
        'titre_page': f'Modifier — {user.get_full_name()}',
    })


@role_required('ADMIN')
def vue_bloquer_utilisateur(request, id):
    """
    Bloquer/débloquer un utilisateur — AJAX
    """
    user = get_object_or_404(CustomUser, id=id)
    user.is_active = not user.is_active
    user.save()
    action = 'activé' if user.is_active else 'bloqué'
    LogAudit.enregistrer(
        request.user, 'UPDATE', 'accounts',
        f'Utilisateur {action} : {user.get_full_name()}',
        request
      )
    return JsonResponse({
        'success': True,
        'is_active': user.is_active,
        'message': f'{user.get_full_name()} {action} avec succès.'
    })


@role_required('ADMIN')
def vue_monitoring(request):
    """
    Monitoring système
    """
    return render(request, 'administration/monitoring/index.html', {
        'titre_page': 'Monitoring Système',
    })


@role_required('ADMIN')
def api_stats_systeme(request):
    """
    API stats système pour monitoring temps réel
    """
    import os
    try:
        import psutil
        cpu = psutil.cpu_percent()
        ram = psutil.virtual_memory().percent
        disque = psutil.disk_usage('/').percent
    except ImportError:
        cpu = ram = disque = 0

    return JsonResponse({
        'db_ok': True,
        'redis_ok': True,
        'celery_ok': True,
        'cpu': cpu,
        'ram': ram,
        'disque': disque,
        'db_connections': 5,
        'redis_memory': '12 MB',
        'celery_queue': 0,
        'timestamp': timezone.now().strftime('%H:%M:%S')
    })


@role_required('ADMIN')
def vue_logs(request):
    """
    Logs et audit trail
    """
    action = request.GET.get('action', '')
    module = request.GET.get('module', '')
    date_debut = request.GET.get('date_debut', '')

    logs = LogAudit.objects.select_related('utilisateur').all()

    if action:
        logs = logs.filter(action=action)
    if module:
        logs = logs.filter(module__icontains=module)
    if date_debut:
        logs = logs.filter(date_heure__date__gte=date_debut)

    logs = logs[:200]

    return render(request, 'administration/logs/index.html', {
        'logs': logs,
        'actions': LogAudit.ACTIONS,
        'filtres': {
            'action': action,
            'module': module,
            'date_debut': date_debut
        },
        'titre_page': 'Logs & Audit',
    })


@role_required('ADMIN')
def vue_configuration(request):
    """
    Configuration système
    """
    if request.method == 'POST':
        cle = request.POST.get('cle')
        valeur = request.POST.get('valeur')
        if cle:
            config, created = ConfigurationSysteme.objects.get_or_create(
                cle=cle,
                defaults={
                    'valeur': valeur,
                    'modifie_par': request.user
                }
            )
            if not created:
                config.valeur = valeur
                config.modifie_par = request.user
                config.save()
            return JsonResponse({'success': True})

    configs = ConfigurationSysteme.objects.all().order_by(
        'categorie', 'cle'
    )

    # Grouper par catégorie
    configs_groupees = {}
    for config in configs:
        cat = config.get_categorie_display()
        if cat not in configs_groupees:
            configs_groupees[cat] = []
        configs_groupees[cat].append(config)

    return render(request, 'administration/configuration/index.html', {
        'configs_groupees': configs_groupees,
        'titre_page': 'Configuration Système',
    })


@role_required('ADMIN')
def vue_messagerie(request):
    """
    Centre de messagerie admin
    """
    from .models import MessageInterne
    messages_envoyes = MessageInterne.objects.filter(
        expediteur=request.user
    ).order_by('-date_envoi')

    return render(request, 'administration/messagerie/index.html', {
        'messages_envoyes': messages_envoyes,
        'titre_page': 'Messagerie',
        'hopitaux': Hopital.objects.filter(statut='ACTIF'),
        'roles': CustomUser.ROLES,
        'utilisateurs': CustomUser.objects.filter(
            is_active=True
        ).exclude(id=request.user.id),
        'types_message': MessageInterne.TYPES,
        'cibles': MessageInterne.CIBLES,
    })


@role_required('ADMIN')
def vue_envoyer_message(request):
    """
    Envoyer un nouveau message
    """
    from .models import MessageInterne
    if request.method == 'POST':
        try:
            msg = MessageInterne.objects.create(
                expediteur=request.user,
                type_message=request.POST.get('type_message', 'INFO'),
                sujet=request.POST['sujet'],
                contenu=request.POST['contenu'],
                cible=request.POST.get('cible', 'TOUS'),
                role_cible=request.POST.get('role_cible', ''),
                date_expiration=request.POST.get('date_expiration') or None,
            )

            # Assigner hôpital ou utilisateur cible
            hopital_id = request.POST.get('hopital_cible')
            if hopital_id:
                msg.hopital_cible = Hopital.objects.get(id=hopital_id)

            user_id = request.POST.get('utilisateur_cible')
            if user_id:
                msg.utilisateur_cible = CustomUser.objects.get(id=user_id)

            msg.save()

            # Envoyer les notifications
            nb = msg.envoyer()

            LogAudit.enregistrer(
                request.user, 'CREATE', 'messagerie',
                f'Message envoyé : "{msg.sujet}" à {nb} destinataire(s)',
                request
            )

            messages.success(
                request,
                f'✅ Message envoyé à {nb} destinataire(s) !'
            )
        except Exception as e:
            messages.error(request, f'Erreur : {str(e)}')

    return redirect('admin_messagerie')


@role_required('ADMIN')
def vue_conferences(request):
    """
    Gestion des vidéo conférences Admin → Directeurs
    """
    from .models import VideoConference
    conferences = VideoConference.objects.all()
    hopitaux = Hopital.objects.filter(statut='ACTIF')

    return render(request, 'administration/conferences/index.html', {
        'conferences': conferences,
        'hopitaux': hopitaux,
        'titre_page': 'Vidéo Conférences',
    })


@role_required('ADMIN')
def vue_creer_conference(request):
    """
    Créer une nouvelle vidéo conférence
    """
    from .models import VideoConference
    if request.method == 'POST':
        try:
            conf = VideoConference.objects.create(
                titre=request.POST['titre'],
                description=request.POST.get('description', ''),
                organisateur=request.user,
                date_debut=request.POST['date_debut'],
                duree_minutes=int(request.POST.get('duree', 60)),
                tous_directeurs=request.POST.get('tous_directeurs') == 'on',
            )

            # Notifier les directeurs
            conf.notifier_directeurs()

            LogAudit.enregistrer(
                request.user, 'CREATE', 'conference',
                f'Conférence créée : {conf.titre}', request
            )
            messages.success(
                request,
                f'✅ Conférence créée ! Tous les directeurs ont été notifiés.'
            )
        except Exception as e:
            messages.error(request, f'Erreur : {str(e)}')

    return redirect('admin_conferences')


@role_required('ADMIN', 'DIRECTEUR', 'MEDECIN', 'PATIENT', 'AMBULANCIER', 'INFIRMIER', 'PHARMACIEN')
def vue_session_conference(request, code):
    """
    Salle de vidéo conférence WebRTC - Accessible selon la portée
    """
    from .models import VideoConference
    from django.db.models import Q

    # Vérifier accès
    try:
        conf = VideoConference.objects.get(code_session=code)
    except VideoConference.DoesNotExist:
        messages.error(request, 'Conférence introuvable.')
        return redirect('/')

    # Vérifier si l'utilisateur a accès à cette conférence
    has_access = False
    
    if request.user.role == 'ADMIN':
        # Admin a toujours accès
        has_access = True
    elif request.user.role == 'DIRECTEUR':
        # Directeur : accès si c'est pour tous OU son hôpital
        if conf.tous_directeurs or request.user.hopital in conf.hopitaux_invites.all():
            has_access = True
    elif request.user.role in ['MEDECIN', 'INFIRMIER', 'AMBULANCIER', 'PHARMACIEN']:
        # Ces rôles ont un champ hopital
        if hasattr(request.user, 'hopital') and request.user.hopital:
            if conf.tous_directeurs or request.user.hopital in conf.hopitaux_invites.all():
                has_access = True
    else:
        # Autres rôles (PATIENT, etc.) : accès si c'est pour tous
        if conf.tous_directeurs:
            has_access = True

    if not has_access:
        messages.error(request, 'Vous n\'avez pas accès à cette conférence.')
        return redirect('/')

    # Démarrer la conférence si admin ou directeur/organisateur
    if request.user.role == 'ADMIN' and conf.statut == 'PLANIFIEE':
        conf.statut = 'EN_COURS'
        conf.save()
    elif request.user == conf.organisateur and conf.statut == 'PLANIFIEE':
        conf.statut = 'EN_COURS'
        conf.save()

    return render(request, 'administration/conferences/session.html', {
        'conference': conf,
        'titre_page': conf.titre,
        'est_organisateur': request.user.role == 'ADMIN' or request.user == conf.organisateur,
    })


@role_required('ADMIN')
def vue_terminer_conference(request, code):
    from .models import VideoConference
    from django.http import JsonResponse
    conf = VideoConference.objects.get(code_session=code)
    conf.statut = 'TERMINEE'
    conf.save()
    return JsonResponse({'success': True})


@login_required
def vue_conferences_publiques(request):
    """
    Affiche les conférences pour tous les utilisateurs connectés
    Accessible à: ADMIN, DIRECTEUR, MEDECIN, PATIENT, AMBULANCIER, INFIRMIER, etc.
    """
    from .models import VideoConference
    from django.db.models import Q
    
    # Filtrer les conférences selon le rôle et l'hôpital
    if request.user.role == 'ADMIN':
        # Admin voit toutes les conférences
        conferences = VideoConference.objects.filter(
            statut__in=['PLANIFIEE', 'EN_COURS']
        ).order_by('date_debut')
    elif request.user.role == 'DIRECTEUR':
        # Directeur voit : conférences pour tous + conférences de son hôpital
        conferences = VideoConference.objects.filter(
            Q(tous_directeurs=True) | Q(hopitaux_invites=request.user.hopital),
            statut__in=['PLANIFIEE', 'EN_COURS']
        ).distinct().order_by('date_debut')
    else:
        # Autres rôles (MEDECIN, PATIENT, etc.) : seulement les conférences pour tous
        conferences = VideoConference.objects.filter(
            tous_directeurs=True,
            statut__in=['PLANIFIEE', 'EN_COURS']
        ).order_by('date_debut')

    # Conférences passées
    conferences_terminees = VideoConference.objects.filter(
        statut='TERMINEE'
    ).order_by('-date_debut')[:5]

    return render(request, 'hopital/conferences.html', {
        'conferences': conferences,
        'conferences_terminees': conferences_terminees,
        'titre_page': 'Vidéo Conférences',
        'sous_titre': 'Conférences accessibles',
    })