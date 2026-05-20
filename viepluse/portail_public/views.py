from django.shortcuts import render


def vue_accueil(request):
    return render(request, 'portail_public/accueil.html')


def vue_carte_hopitaux(request):
    return render(request, 'portail_public/carte.html')


def vue_urgence_publique(request):
    return render(request, 'portail_public/urgence.html')


def vue_dons_sang(request):
    return render(request, 'portail_public/sang.html')


def vue_actualites(request):
    return render(request, 'portail_public/actualites.html')


def vue_mission(request):
    return render(request, 'portail_public/mission.html')


def vue_contact(request):
    return render(request, 'portail_public/contact.html')