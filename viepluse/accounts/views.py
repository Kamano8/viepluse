from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import FormulaireConnexion, FormulaireInscription, FormulaireProfilUtilisateur, FormulaireReinitialisationMotDePasse
from .models import CustomUser, Notification
from django.core.mail import send_mail
import random
from django.utils.crypto import get_random_string
from django.http import JsonResponse


def vue_connexion(request):
    if request.user.is_authenticated:
        return redirect(request.user.get_dashboard_url())

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, f'Bienvenue {user.get_full_name()} !')
            return redirect(request.GET.get('next', user.get_dashboard_url()))
        else:
            messages.error(request, 'Identifiants incorrects.')

    form = FormulaireConnexion(request)
    return render(request, 'accounts/connexion.html', {'form': form})


def vue_deconnexion(request):
    logout(request)
    messages.info(request, 'Vous avez été déconnecté.')
    return redirect('connexion')


def vue_inscription(request):
    """
    Toute personne qui s'inscrit devient automatiquement PATIENT
    """
    if request.user.is_authenticated:
        return redirect(request.user.get_dashboard_url())

    if request.method == 'POST':
        form = FormulaireInscription(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            # ✅ FORCER le rôle PATIENT — toujours
            user.role = 'PATIENT'
            user.save()

            # Créer notification de bienvenue
            Notification.objects.create(
                destinataire=user,
                type='INFO',
                titre='Bienvenue sur ViePlus !',
                message=(
                    'Votre compte patient a été créé avec succès. '
                    'Créez maintenant votre dossier médical.'
                ),
                lien='/patient/creer/'
            )

            messages.success(
                request,
                '✅ Compte créé ! Connectez-vous maintenant.'
            )
            return redirect('connexion')
        else:
            messages.error(request, 'Erreur dans le formulaire.')
    else:
        form = FormulaireInscription()

    return render(request, 'accounts/inscription.html', {'form': form})


@login_required
def vue_profil(request):
    if request.method == 'POST':
        form = FormulaireProfilUtilisateur(
            request.POST, request.FILES,
            instance=request.user
        )
        if form.is_valid():
            form.save()
            messages.success(request, 'Profil mis à jour !')
            return redirect('profil')
    else:
        form = FormulaireProfilUtilisateur(instance=request.user)
    return render(request, 'accounts/profil.html', {'form': form})


@login_required
def vue_notifications(request):
    notifications = Notification.objects.filter(
        destinataire=request.user
    ).order_by('-date_creation')
    notifications.filter(lue=False).update(lue=True)
    return render(request, 'accounts/notifications.html', {
        'notifications': notifications
    })


@login_required
def vue_redirect(request):
    return redirect(request.user.get_dashboard_url())


def vue_reinitialisation_mot_de_passe(request):
    if request.method == 'POST':
        form = FormulaireReinitialisationMotDePasse(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            code_verification = form.cleaned_data['code_verification']
            nouveau_mot_de_passe = form.cleaned_data['nouveau_mot_de_passe']

            # Vérification du code de vérification
            if 'code_envoye' in request.session and code_verification == request.session['code_envoye']:
                try:
                    user = CustomUser.objects.get(email=email)
                    user.set_password(nouveau_mot_de_passe)
                    user.save()
                    messages.success(request, 'Votre mot de passe a été réinitialisé avec succès.')
                    return redirect('connexion')
                except CustomUser.DoesNotExist:
                    messages.error(request, "Aucun utilisateur n'est associé à cet email.")
            else:
                messages.error(request, 'Code de vérification invalide.')
        else:
            messages.error(request, 'Veuillez remplir correctement le formulaire.')
    elif request.method == 'GET' and 'email' in request.GET:
        email = request.GET['email']
        try:
            user = CustomUser.objects.get(email=email)
            code_verification = str(random.randint(100000, 999999))
            request.session['code_envoye'] = code_verification

            # Envoi de l'email avec le code de vérification
            send_mail(
                'Code de vérification',
                f'Bonjour {user.get_full_name()},\n\nVotre code de vérification est : {code_verification}.\n\nUtilisez ce code pour définir un nouveau mot de passe.',
                'votre_adresse_email@gmail.com',
                [email],
            )
            return JsonResponse({'message': 'Code envoyé avec succès.'})
        except CustomUser.DoesNotExist:
            return JsonResponse({'error': "Aucun utilisateur n'est associé à cet email."}, status=400)

    form = FormulaireReinitialisationMotDePasse()
    return render(request, 'accounts/reinitialisation_mot_de_passe.html', {'form': form})