from django import forms
from django.utils import timezone
from datetime import date, timedelta
from .models import Consultation, Ordonnance, RendezVous


class FormulaireConsultation(forms.ModelForm):
    """
    Formulaire de création d'une consultation
    """
    class Meta:
        model = Consultation
        fields = [
            'patient', 'type_consultation', 'motif',
            'anamnese', 'examen_clinique', 'diagnostic',
            'traitement', 'notes', 'fichier', 'prochain_rdv'
        ]
        widgets = {
            'patient': forms.Select(attrs={
                'class': 'form-select'
            }),
            'type_consultation': forms.Select(attrs={
                'class': 'form-select'
            }),
            'motif': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 2,
                'placeholder': 'Motif de la consultation...'
            }),
            'anamnese': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 3,
                'placeholder': 'Historique de la maladie...'
            }),
            'examen_clinique': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 3,
                'placeholder': 'Résultats de l\'examen clinique...'
            }),
            'diagnostic': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 2,
                'placeholder': 'Diagnostic principal et différentiel...'
            }),
            'traitement': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 3,
                'placeholder': 'Traitement prescrit...'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 2,
                'placeholder': 'Notes supplémentaires...'
            }),
            'fichier': forms.FileInput(attrs={
                'class': 'form-control'
            }),
            'prochain_rdv': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
        }


class FormulaireOrdonnance(forms.ModelForm):
    """
    Formulaire de rédaction d'ordonnance
    """
    date_expiration = forms.DateField(
        initial=date.today() + timedelta(days=30),
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )

    class Meta:
        model = Ordonnance
        fields = ['patient', 'medicaments', 'instructions', 'date_expiration']
        widgets = {
            'patient': forms.Select(attrs={'class': 'form-select'}),
            'medicaments': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 6,
                'placeholder': (
                    'Ex:\n'
                    '- Paracétamol 500mg : 1 comprimé × 3/jour pendant 5 jours\n'
                    '- Amoxicilline 500mg : 1 gélule × 2/jour pendant 7 jours'
                )
            }),
            'instructions': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 3,
                'placeholder': 'Instructions au patient...'
            }),
        }