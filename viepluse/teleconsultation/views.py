from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import Consultation
from viepluse.accounts.decorators import role_required

@role_required('MEDECIN', 'PATIENT', 'ADMIN', 'DIRECTEUR')
def rdv(request):
    """Liste des téléconsultations de l'utilisateur (Patient ou Médecin)"""
    if request.user.role == 'MEDECIN':
        consultations = Consultation.objects.filter(medecin=request.user)
    elif request.user.role == 'PATIENT':
        consultations = Consultation.objects.filter(patient=request.user)
    else:
        # Admin ou Directeur peuvent voir toutes les consultations
        consultations = Consultation.objects.all()

    return render(request, 'teleconsultation/liste.html', {
        'consultations': consultations,
        'titre_page': 'Téléconsultations'
    })

@role_required('MEDECIN', 'PATIENT', 'ADMIN', 'DIRECTEUR')
def detail_rdv(request, code_session):
    """Détails d'une consultation spécifique"""
    consultation = get_object_or_404(Consultation, code_session=code_session)
    
    # Vérification de sécurité : l'utilisateur doit être le patient ou le médecin concerné
    if request.user != consultation.patient and request.user != consultation.medecin:
        messages.error(request, "Vous n'avez pas accès à ce rendez-vous.")
        return redirect('teleconsultation_rdv')

    return render(request, 'teleconsultation/detail.html', {
        'consultation': consultation,
        'titre_page': f"Consultation du {consultation.date_heure.strftime('%d/%m/%Y')}"
    })

@role_required('MEDECIN', 'PATIENT', 'ADMIN', 'DIRECTEUR')
def rejoindre_appel(request, code_session):
    """Lance l'interface vidéo WebRTC"""
    consultation = get_object_or_404(Consultation, code_session=code_session)
    
    if request.user != consultation.patient and request.user != consultation.medecin:
        return redirect('teleconsultation_rdv')

    # Si le médecin rejoint, on peut passer le statut en 'EN_COURS'
    if request.user.role == 'MEDECIN' and consultation.statut == 'PLANIFIEE':
        consultation.statut = 'EN_COURS'
        consultation.save()

    return render(request, 'teleconsultation/appel_video.html', {
        'consultation': consultation,
        'room_id': str(consultation.code_session)
    })
