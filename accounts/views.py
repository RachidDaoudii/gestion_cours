from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import CustomUser, ProfilProfesseur, ProfilEleve, Matiere
from .forms import (ConnexionForm, InscriptionForm, ProfilUtilisateurForm,
                    ProfilProfesseurForm, ProfilEleveForm, MatiereForm, AdminUserForm,
                    AdminCreateUserForm)
from courses.models import Cours, CreneauDisponible, Reservation
from evaluations.models import Evaluation
from notifications.models import Notification


def connexion(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = ConnexionForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        login(request, user)
        messages.success(request, f'Bienvenue, {user.get_full_name() or user.username} !')
        if user.is_admin or user.is_staff:
            return redirect('admin_utilisateurs')
        return redirect('dashboard')
    return render(request, 'accounts/connexion.html', {'form': form})


def inscription(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = InscriptionForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, 'Compte créé avec succès ! Bienvenue !')
        return redirect('dashboard')
    return render(request, 'accounts/inscription.html', {'form': form})


def deconnexion(request):
    logout(request)
    return redirect('login')


@login_required
def dashboard(request):
    user = request.user
    ctx = {'user': user}

    if user.is_admin or user.is_staff:
        ctx['total_professeurs'] = CustomUser.objects.filter(role='professeur').count()
        ctx['total_eleves'] = CustomUser.objects.filter(role='eleve').count()
        ctx['total_cours'] = Cours.objects.count()
        ctx['total_reservations'] = Reservation.objects.count()
        ctx['reservations_recentes'] = Reservation.objects.select_related(
            'eleve', 'creneau__professeur__profil_professeur'
        ).order_by('-date_creation')[:5]
        ctx['professeurs_recents'] = CustomUser.objects.filter(role='professeur').order_by('-date_joined')[:5]
    elif user.is_professeur:
        try:
            profil = user.profil_professeur
            ctx['profil'] = profil
            ctx['mes_creneaux'] = CreneauDisponible.objects.filter(professeur=profil).count()
            ctx['mes_reservations'] = Reservation.objects.filter(
                creneau__professeur=profil).select_related('eleve').order_by('date_seance')[:5]
            ctx['nb_reservations'] = Reservation.objects.filter(creneau__professeur=profil).count()
            ctx['nb_eleves'] = Reservation.objects.filter(
                creneau__professeur=profil).values('eleve').distinct().count()
            ctx['prochaines_seances'] = Reservation.objects.filter(
                creneau__professeur=profil, statut='confirme'
            ).order_by('date_seance')[:3]
        except ProfilProfesseur.DoesNotExist:
            ProfilProfesseur.objects.create(utilisateur=user)
    elif user.is_eleve:
        try:
            profil = user.profil_eleve
            ctx['profil'] = profil
            ctx['mes_reservations'] = Reservation.objects.filter(
                eleve=user).select_related('creneau__professeur__utilisateur').order_by('date_seance')[:5]
            ctx['nb_reservations'] = Reservation.objects.filter(eleve=user).count()
            ctx['prochaines_seances'] = Reservation.objects.filter(
                eleve=user, statut='confirme'
            ).order_by('date_seance')[:3]
            ctx['mes_evaluations'] = Evaluation.objects.filter(eleve=user).order_by('-date_evaluation')[:3]
        except ProfilEleve.DoesNotExist:
            ProfilEleve.objects.create(utilisateur=user)

    return render(request, 'accounts/dashboard.html', ctx)


@login_required
def profil(request):
    user = request.user
    user_form = ProfilUtilisateurForm(request.POST or None, request.FILES or None, instance=user)
    profil_form = None

    if user.is_professeur:
        try:
            p = user.profil_professeur
        except ProfilProfesseur.DoesNotExist:
            p = ProfilProfesseur.objects.create(utilisateur=user)
        profil_form = ProfilProfesseurForm(request.POST or None, instance=p)
    elif user.is_eleve:
        try:
            p = user.profil_eleve
        except ProfilEleve.DoesNotExist:
            p = ProfilEleve.objects.create(utilisateur=user)
        profil_form = ProfilEleveForm(request.POST or None, instance=p)

    if request.method == 'POST':
        forms_valid = user_form.is_valid()
        if profil_form:
            forms_valid = forms_valid and profil_form.is_valid()
        if forms_valid:
            user_form.save()
            if profil_form:
                profil_form.save()
            messages.success(request, 'Profil mis à jour avec succès !')
            return redirect('profil')

    return render(request, 'accounts/profil.html', {'user_form': user_form, 'profil_form': profil_form})


@login_required
def liste_professeurs(request):
    matiere_id = request.GET.get('matiere')
    niveau = request.GET.get('niveau')
    recherche = request.GET.get('q')

    professeurs = ProfilProfesseur.objects.filter(disponible=True).select_related(
        'utilisateur').prefetch_related('matieres')

    if matiere_id:
        professeurs = professeurs.filter(matieres__id=matiere_id)
    if niveau:
        professeurs = professeurs.filter(niveaux=niveau)
    if recherche:
        professeurs = professeurs.filter(
            Q(utilisateur__first_name__icontains=recherche) |
            Q(utilisateur__last_name__icontains=recherche) |
            Q(matieres__nom__icontains=recherche)
        ).distinct()

    matieres = Matiere.objects.all()
    niveaux = ProfilProfesseur.NIVEAU_CHOICES
    return render(request, 'accounts/liste_professeurs.html', {
        'professeurs': professeurs, 'matieres': matieres, 'niveaux': niveaux,
        'matiere_selectee': matiere_id, 'niveau_selectionne': niveau, 'recherche': recherche
    })


@login_required
def detail_professeur(request, pk):
    profil = get_object_or_404(ProfilProfesseur, pk=pk)
    creneaux = CreneauDisponible.objects.filter(professeur=profil, est_disponible=True).order_by('jour', 'heure_debut')
    evaluations = Evaluation.objects.filter(professeur=profil).order_by('-date_evaluation')[:5]
    return render(request, 'accounts/detail_professeur.html', {
        'profil': profil, 'creneaux': creneaux, 'evaluations': evaluations
    })


# Admin: gestion des utilisateurs
@login_required
def admin_liste_utilisateurs(request):
    if not (request.user.is_admin or request.user.is_staff):
        messages.error(request, 'Accès refusé.')
        return redirect('dashboard')
    role = request.GET.get('role', '')
    users = CustomUser.objects.all().order_by('-date_joined')
    if role:
        users = users.filter(role=role)
    return render(request, 'accounts/admin_utilisateurs.html', {'users': users, 'role_filtre': role})


@login_required
def admin_creer_utilisateur(request):
    if not (request.user.is_admin or request.user.is_staff):
        messages.error(request, 'Accès refusé.')
        return redirect('dashboard')
    form = AdminCreateUserForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        messages.success(request, f'Utilisateur « {user.get_full_name() or user.username} » créé avec succès.')
        return redirect('admin_utilisateurs')
    return render(request, 'accounts/admin_creer_utilisateur.html', {'form': form})


@login_required
def admin_modifier_utilisateur(request, pk):
    if not (request.user.is_admin or request.user.is_staff):
        return redirect('dashboard')
    user = get_object_or_404(CustomUser, pk=pk)
    form = AdminUserForm(request.POST or None, instance=user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Utilisateur modifié avec succès.')
        return redirect('admin_utilisateurs')
    return render(request, 'accounts/admin_modifier_utilisateur.html', {'form': form, 'user_cible': user})


@login_required
def admin_supprimer_utilisateur(request, pk):
    if not (request.user.is_admin or request.user.is_staff):
        return redirect('dashboard')
    user = get_object_or_404(CustomUser, pk=pk)
    if request.method == 'POST':
        user.delete()
        messages.success(request, 'Utilisateur supprimé.')
        return redirect('admin_utilisateurs')
    return render(request, 'accounts/confirmer_suppression.html', {'objet': user, 'type': 'utilisateur'})


# Gestion matières (admin)
@login_required
def liste_matieres(request):
    if not (request.user.is_admin or request.user.is_staff):
        return redirect('dashboard')
    matieres = Matiere.objects.all()
    return render(request, 'accounts/matieres.html', {'matieres': matieres})


@login_required
def creer_matiere(request):
    if not (request.user.is_admin or request.user.is_staff):
        return redirect('dashboard')
    form = MatiereForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Matière créée avec succès.')
        return redirect('liste_matieres')
    return render(request, 'accounts/form_matiere.html', {'form': form, 'titre': 'Nouvelle Matière'})


@login_required
def modifier_matiere(request, pk):
    if not (request.user.is_admin or request.user.is_staff):
        return redirect('dashboard')
    matiere = get_object_or_404(Matiere, pk=pk)
    form = MatiereForm(request.POST or None, instance=matiere)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Matière modifiée.')
        return redirect('liste_matieres')
    return render(request, 'accounts/form_matiere.html', {'form': form, 'titre': 'Modifier la Matière'})


@login_required
def supprimer_matiere(request, pk):
    if not (request.user.is_admin or request.user.is_staff):
        return redirect('dashboard')
    matiere = get_object_or_404(Matiere, pk=pk)
    if request.method == 'POST':
        matiere.delete()
        messages.success(request, 'Matière supprimée.')
        return redirect('liste_matieres')
    return render(request, 'accounts/confirmer_suppression.html', {'objet': matiere, 'type': 'matière'})
