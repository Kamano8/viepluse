from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages


def role_required(*roles):
    """
    Décorateur qui vérifie le rôle de l'utilisateur.
    Redirige vers la page de connexion si non autorisé.
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            # Vérifier si connecté
            if not request.user.is_authenticated:
                messages.error(
                    request,
                    'Veuillez vous connecter pour accéder à cette page.'
                )
                return redirect('connexion')

            # Vérifier le rôle
            if request.user.role not in roles:
                messages.error(
                    request,
                    'Vous n\'avez pas accès à cette section.'
                )
                return redirect(request.user.get_dashboard_url())

            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


def login_requis(view_func):
    """
    Décorateur simple — connexion obligatoire
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('connexion')
        return view_func(request, *args, **kwargs)
    return wrapper