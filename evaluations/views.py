from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django import forms
from .models import Evaluation, EvaluationProfesseur
from accounts.models import CustomUser, ProfilProfesseur, Matiere
from notifications.models import Notification


class EvaluationForm(forms.ModelForm):
    class Meta:
        model = Evaluation
        fields = ['eleve', 'matiere', 'titre', 'description', 'note', 'appreciation',
                  'commentaire', 'points_forts', 'points_ameliorer', 'date_evaluation']
        widgets = {
            'eleve': forms.Select(attrs={'class': 'form-select'}),
            'matiere': forms.Select(attrs={'class': 'form-select'}),
            'titre': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'note': forms.Select(attrs={'class': 'form-select'}),
            'appreciation': forms.Select(attrs={'class': 'form-select'}),
            'commentaire': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'points_forts': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'points_ameliorer': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'date_evaluation': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }
        labels = {
            'eleve': 'Élève', 'matiere': 'Matière', 'titre': 'Titre', 'description': 'Description',
            'note': 'Note (/20)', 'appreciation': 'Appréciation', 'commentaire': 'Commentaire',
            'points_forts': 'Points forts', 'points_ameliorer': 'Points à améliorer',
            'date_evaluation': 'Date d\'évaluation',
        }


class EvaluationProfesseurForm(forms.ModelForm):
    class Meta:
        model = EvaluationProfesseur
        fields = ['note', 'commentaire']
        widgets = {
            'note': forms.Select(attrs={'class': 'form-select'}),
            'commentaire': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }
        labels = {'note': 'Note (étoiles /5)', 'commentaire': 'Commentaire'}


@login_required
def liste_evaluations(request):
    if request.user.is_professeur:
        try:
            profil = request.user.profil_professeur
            evals = Evaluation.objects.filter(professeur=profil).select_related('eleve', 'matiere')
        except ProfilProfesseur.DoesNotExist:
            evals = Evaluation.objects.none()
    elif request.user.is_eleve:
        evals = Evaluation.objects.filter(eleve=request.user).select_related('professeur__utilisateur', 'matiere')
    else:
        evals = Evaluation.objects.all().select_related('eleve', 'professeur__utilisateur', 'matiere')
    return render(request, 'evaluations/liste.html', {'evaluations': evals})


@login_required
def creer_evaluation(request):
    if not (request.user.is_professeur or request.user.is_admin or request.user.is_staff):
        messages.error(request, 'Accès refusé.')
        return redirect('liste_evaluations')
    try:
        profil = request.user.profil_professeur
    except ProfilProfesseur.DoesNotExist:
        profil = ProfilProfesseur.objects.create(utilisateur=request.user)

    form = EvaluationForm(request.POST or None)
    # Filtrer élèves par ceux qui ont eu des cours avec ce prof
    if request.user.is_professeur:
        from courses.models import Reservation
        eleve_ids = Reservation.objects.filter(
            creneau__professeur=profil
        ).values_list('eleve_id', flat=True).distinct()
        form.fields['eleve'].queryset = CustomUser.objects.filter(id__in=eleve_ids, role='eleve')
        # Matières du prof en priorité, sinon toutes les matières disponibles
        matieres_prof = profil.matieres.all()
        form.fields['matiere'].queryset = matieres_prof if matieres_prof.exists() else Matiere.objects.all()

    if request.method == 'POST' and form.is_valid():
        eval_obj = form.save(commit=False)
        if request.user.is_professeur:
            eval_obj.professeur = profil
        eval_obj.save()
        Notification.objects.create(
            destinataire=eval_obj.eleve,
            titre='Nouvelle évaluation',
            message=f'Vous avez reçu une évaluation en {eval_obj.matiere} du {eval_obj.date_evaluation}.',
            type_notif='evaluation',
            lien=f'/evaluations/{eval_obj.pk}/'
        )
        messages.success(request, 'Évaluation créée.')
        return redirect('liste_evaluations')
    return render(request, 'evaluations/form.html', {'form': form, 'titre': 'Nouvelle Évaluation'})


@login_required
def detail_evaluation(request, pk):
    evaluation = get_object_or_404(Evaluation, pk=pk)
    user = request.user
    if not (user.is_admin or user.is_staff or evaluation.eleve == user or
            (user.is_professeur and evaluation.professeur.utilisateur == user)):
        messages.error(request, 'Accès refusé.')
        return redirect('liste_evaluations')
    return render(request, 'evaluations/detail.html', {'evaluation': evaluation})


@login_required
def modifier_evaluation(request, pk):
    evaluation = get_object_or_404(Evaluation, pk=pk)
    if not (request.user.is_admin or (request.user.is_professeur and evaluation.professeur.utilisateur == request.user)):
        return redirect('liste_evaluations')
    form = EvaluationForm(request.POST or None, instance=evaluation)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Évaluation modifiée.')
        return redirect('liste_evaluations')
    return render(request, 'evaluations/form.html', {'form': form, 'titre': 'Modifier l\'Évaluation'})


@login_required
def supprimer_evaluation(request, pk):
    evaluation = get_object_or_404(Evaluation, pk=pk)
    if not (request.user.is_admin or (request.user.is_professeur and evaluation.professeur.utilisateur == request.user)):
        return redirect('liste_evaluations')
    if request.method == 'POST':
        evaluation.delete()
        messages.success(request, 'Évaluation supprimée.')
        return redirect('liste_evaluations')
    return render(request, 'evaluations/confirmer_suppression.html', {'objet': evaluation})


@login_required
def noter_professeur(request, prof_pk):
    if not request.user.is_eleve:
        return redirect('dashboard')
    profil = get_object_or_404(ProfilProfesseur, pk=prof_pk)
    existing = EvaluationProfesseur.objects.filter(eleve=request.user, professeur=profil).first()
    form = EvaluationProfesseurForm(request.POST or None, instance=existing)
    if request.method == 'POST' and form.is_valid():
        note_obj = form.save(commit=False)
        note_obj.eleve = request.user
        note_obj.professeur = profil
        note_obj.save()
        # Mettre à jour la moyenne
        notes = EvaluationProfesseur.objects.filter(professeur=profil)
        profil.note_moyenne = sum(n.note for n in notes) / notes.count()
        profil.nb_evaluations = notes.count()
        profil.save()
        messages.success(request, 'Note envoyée !')
        return redirect('detail_professeur', pk=prof_pk)
    return render(request, 'evaluations/noter_prof.html', {'form': form, 'profil': profil})
