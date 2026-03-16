from django import forms
from .models import Cours, CreneauDisponible, Reservation, Seance


class CoursForm(forms.ModelForm):
    class Meta:
        model = Cours
        fields = ['matiere', 'titre', 'description', 'type_cours', 'tarif', 'duree_minutes', 'niveau_cible', 'actif']
        widgets = {
            'matiere': forms.Select(attrs={'class': 'form-select'}),
            'titre': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'type_cours': forms.Select(attrs={'class': 'form-select'}),
            'tarif': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.50'}),
            'duree_minutes': forms.NumberInput(attrs={'class': 'form-control'}),
            'niveau_cible': forms.TextInput(attrs={'class': 'form-control'}),
        }
        labels = {
            'matiere': 'Matière', 'titre': 'Titre', 'description': 'Description',
            'type_cours': 'Type de cours', 'tarif': 'Tarif (€/h)', 'duree_minutes': 'Durée (minutes)',
            'niveau_cible': 'Niveau cible', 'actif': 'Actif',
        }


class CreneauForm(forms.ModelForm):
    class Meta:
        model = CreneauDisponible
        fields = ['jour', 'heure_debut', 'heure_fin', 'est_disponible', 'recurrent', 'date_specifique']
        widgets = {
            'jour': forms.Select(attrs={'class': 'form-select'}),
            'heure_debut': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'heure_fin': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'date_specifique': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }
        labels = {
            'jour': 'Jour', 'heure_debut': 'Heure de début', 'heure_fin': 'Heure de fin',
            'est_disponible': 'Disponible', 'recurrent': 'Récurrent (hebdomadaire)',
            'date_specifique': 'Date spécifique (si non récurrent)',
        }

    def clean(self):
        cleaned_data = super().clean()
        debut = cleaned_data.get('heure_debut')
        fin = cleaned_data.get('heure_fin')
        if debut and fin and debut >= fin:
            raise forms.ValidationError("L'heure de fin doit être après l'heure de début.")
        return cleaned_data


class ReservationForm(forms.ModelForm):
    class Meta:
        model = Reservation
        fields = ['cours', 'date_seance', 'heure_debut', 'heure_fin', 'notes_eleve']
        widgets = {
            'cours': forms.Select(attrs={'class': 'form-select'}),
            'date_seance': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'heure_debut': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'heure_fin': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'notes_eleve': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
        labels = {
            'cours': 'Cours souhaité', 'date_seance': 'Date', 'heure_debut': 'Heure de début',
            'heure_fin': 'Heure de fin', 'notes_eleve': 'Notes / Demandes particulières',
        }


class SeanceForm(forms.ModelForm):
    class Meta:
        model = Seance
        fields = ['compte_rendu', 'travail_effectue', 'devoirs', 'progression', 'realise']
        widgets = {
            'compte_rendu': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'travail_effectue': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'devoirs': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'progression': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'max': 100}),
        }
        labels = {
            'compte_rendu': 'Compte rendu', 'travail_effectue': 'Travail effectué',
            'devoirs': 'Devoirs assignés', 'progression': 'Progression (%)', 'realise': 'Séance réalisée',
        }


class StatutReservationForm(forms.ModelForm):
    class Meta:
        model = Reservation
        fields = ['statut', 'notes_professeur']
        widgets = {
            'statut': forms.Select(attrs={'class': 'form-select'}),
            'notes_professeur': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
        labels = {'statut': 'Statut', 'notes_professeur': 'Notes du professeur'}
