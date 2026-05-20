from django import forms
from .models import Patient, SigneVital


class FormulairePatient(forms.ModelForm):
    """
    Formulaire de création/modification dossier patient
    """
    date_naissance = forms.DateField(
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        }),
        label='Date de naissance'
    )

    class Meta:
        model = Patient
        fields = [
            'nom', 'prenom', 'date_naissance', 'sexe',
            'photo', 'groupe_sanguin', 'allergies',
            'maladies_chroniques', 'medicaments_en_cours',
            'antecedents_chirurgicaux', 'telephone',
            'adresse', 'ville', 'pays',
            'contact_urgence_nom', 'contact_urgence_tel',
            'contact_urgence_lien',
        ]
        widgets = {
            'nom': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nom de famille'
            }),
            'prenom': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Prénom'
            }),
            'sexe': forms.Select(attrs={'class': 'form-select'}),
            'photo': forms.FileInput(attrs={'class': 'form-control'}),
            'groupe_sanguin': forms.Select(attrs={'class': 'form-select'}),
            'allergies': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 3,
                'placeholder': 'Ex: Pénicilline, Aspirine...'
            }),
            'maladies_chroniques': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 3,
                'placeholder': 'Ex: Diabète, Hypertension...'
            }),
            'medicaments_en_cours': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 3,
                'placeholder': 'Ex: Metformine 500mg...'
            }),
            'antecedents_chirurgicaux': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 2,
                'placeholder': 'Ex: Appendicectomie 2018...'
            }),
            'telephone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+224 6XX XX XX XX'
            }),
            'adresse': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 2
            }),
            'ville': forms.TextInput(attrs={'class': 'form-control'}),
            'pays': forms.TextInput(attrs={'class': 'form-control'}),
            'contact_urgence_nom': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nom du contact d\'urgence'
            }),
            'contact_urgence_tel': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+224 6XX XX XX XX'
            }),
            'contact_urgence_lien': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: Père, Mère, Conjoint(e)...'
            }),
        }


class FormulaireSignesVitaux(forms.ModelForm):
    """
    Formulaire de saisie des signes vitaux
    """
    class Meta:
        model = SigneVital
        fields = [
            'tension_systolique', 'tension_diastolique',
            'frequence_cardiaque', 'temperature',
            'poids', 'taille', 'saturation_oxygene'
        ]
        widgets = {
            'tension_systolique': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '120'
            }),
            'tension_diastolique': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '80'
            }),
            'frequence_cardiaque': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '72'
            }),
            'temperature': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '37.0', 'step': '0.1'
            }),
            'poids': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '70.0', 'step': '0.1'
            }),
            'taille': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '170', 'step': '0.1'
            }),
            'saturation_oxygene': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '98'
            }),
        }