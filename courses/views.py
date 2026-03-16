from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import Cours, CreneauDisponible, Reservation, Seance
from .forms import CoursForm, CreneauForm, ReservationForm, SeanceForm, StatutReservationForm
from accounts.models import ProfilProfesseur
from notifications.models import Notification


@login_required
def liste_cours(request):
    if request.user.is_professeur:
        try:
            profil = request.user.profil_professeur
            cours = Cours.objects.filter(professeur=profil).select_related('matiere')
        except ProfilProfesseur.DoesNotExist:
            cours = Cours.objects.none()
    elif request.user.is_admin or request.user.is_staff:
        cours = Cours.objects.all().select_related('professeur__utilisateur', 'matiere')
    else:
        cours = Cours.objects.filter(actif=True).select_related('professeur__utilisateur', 'matiere')
    return render(request, 'courses/liste_cours.html', {'cours': cours})


@login_required
def creer_cours(request):
    if not request.user.is_professeur:
        messages.error(request, 'Seuls les professeurs peuvent créer des cours.')
        return redirect('liste_cours')
    try:
        profil = request.user.profil_professeur
    except ProfilProfesseur.DoesNotExist:
        profil = ProfilProfesseur.objects.create(utilisateur=request.user)

    from accounts.models import Matiere
    form = CoursForm(request.POST or None)
    # Matières du prof en priorité, sinon toutes les matières disponibles
    matieres_prof = profil.matieres.all()
    form.fields['matiere'].queryset = matieres_prof if matieres_prof.exists() else Matiere.objects.all()
    if request.method == 'POST' and form.is_valid():
        cours = form.save(commit=False)
        cours.professeur = profil
        cours.save()
        messages.success(request, 'Cours créé avec succès !')
        return redirect('liste_cours')
    return render(request, 'courses/form_cours.html', {'form': form, 'titre': 'Nouveau Cours'})


@login_required
def modifier_cours(request, pk):
    cours = get_object_or_404(Cours, pk=pk)
    if not (request.user.is_admin or (request.user.is_professeur and cours.professeur.utilisateur == request.user)):
        messages.error(request, 'Accès refusé.')
        return redirect('liste_cours')
    from accounts.models import Matiere
    form = CoursForm(request.POST or None, instance=cours)
    profil = cours.professeur
    matieres_prof = profil.matieres.all()
    form.fields['matiere'].queryset = matieres_prof if matieres_prof.exists() else Matiere.objects.all()
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Cours modifié.')
        return redirect('liste_cours')
    return render(request, 'courses/form_cours.html', {'form': form, 'titre': 'Modifier le Cours', 'cours': cours})


@login_required
def supprimer_cours(request, pk):
    cours = get_object_or_404(Cours, pk=pk)
    if not (request.user.is_admin or (request.user.is_professeur and cours.professeur.utilisateur == request.user)):
        return redirect('liste_cours')
    if request.method == 'POST':
        cours.delete()
        messages.success(request, 'Cours supprimé.')
        return redirect('liste_cours')
    return render(request, 'courses/confirmer_suppression.html', {'objet': cours, 'type': 'cours'})


# Créneaux
@login_required
def mes_creneaux(request):
    if not request.user.is_professeur:
        return redirect('dashboard')
    profil = request.user.profil_professeur
    creneaux = CreneauDisponible.objects.filter(professeur=profil).order_by('jour', 'heure_debut')
    return render(request, 'courses/mes_creneaux.html', {'creneaux': creneaux})


@login_required
def creer_creneau(request):
    if not request.user.is_professeur:
        return redirect('dashboard')
    profil = request.user.profil_professeur
    form = CreneauForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        creneau = form.save(commit=False)
        creneau.professeur = profil
        creneau.save()
        messages.success(request, 'Créneau ajouté avec succès !')
        return redirect('mes_creneaux')
    return render(request, 'courses/form_creneau.html', {'form': form, 'titre': 'Nouveau Créneau'})


@login_required
def modifier_creneau(request, pk):
    if not request.user.is_professeur:
        return redirect('dashboard')
    creneau = get_object_or_404(CreneauDisponible, pk=pk, professeur=request.user.profil_professeur)
    form = CreneauForm(request.POST or None, instance=creneau)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Créneau modifié.')
        return redirect('mes_creneaux')
    return render(request, 'courses/form_creneau.html', {'form': form, 'titre': 'Modifier le Créneau'})


@login_required
def supprimer_creneau(request, pk):
    if not request.user.is_professeur:
        return redirect('dashboard')
    creneau = get_object_or_404(CreneauDisponible, pk=pk, professeur=request.user.profil_professeur)
    if request.method == 'POST':
        creneau.delete()
        messages.success(request, 'Créneau supprimé.')
        return redirect('mes_creneaux')
    return render(request, 'courses/confirmer_suppression.html', {'objet': creneau, 'type': 'créneau'})


# Réservations
@login_required
def reserver_creneau(request, creneau_pk):
    if not request.user.is_eleve:
        messages.error(request, 'Seuls les élèves peuvent réserver des créneaux.')
        return redirect('liste_professeurs')
    creneau = get_object_or_404(CreneauDisponible, pk=creneau_pk, est_disponible=True)
    cours_disponibles = Cours.objects.filter(professeur=creneau.professeur, actif=True)
    form = ReservationForm(request.POST or None)
    form.fields['cours'].queryset = cours_disponibles

    if request.method == 'POST' and form.is_valid():
        reservation = form.save(commit=False)
        reservation.eleve = request.user
        reservation.creneau = creneau
        reservation.heure_debut = creneau.heure_debut
        reservation.heure_fin = creneau.heure_fin
        reservation.save()
        # Notification au professeur
        Notification.objects.create(
            destinataire=creneau.professeur.utilisateur,
            titre='Nouvelle réservation',
            message=f'{request.user.get_full_name()} a réservé un créneau le {reservation.date_seance}.',
            type_notif='reservation',
            lien=f'/courses/reservations/{reservation.pk}/'
        )
        messages.success(request, 'Réservation envoyée ! Le professeur va confirmer votre créneau.')
        return redirect('mes_reservations')

    return render(request, 'courses/reserver.html', {
        'form': form, 'creneau': creneau, 'cours_disponibles': cours_disponibles
    })


@login_required
def mes_reservations(request):
    if request.user.is_eleve:
        reservations = Reservation.objects.filter(eleve=request.user).select_related(
            'creneau__professeur__utilisateur', 'cours__matiere').order_by('-date_seance')
    elif request.user.is_professeur:
        reservations = Reservation.objects.filter(
            creneau__professeur=request.user.profil_professeur
        ).select_related('eleve', 'cours__matiere').order_by('-date_seance')
    else:
        reservations = Reservation.objects.all().select_related(
            'eleve', 'creneau__professeur__utilisateur').order_by('-date_seance')

    statut_filtre = request.GET.get('statut', '')
    if statut_filtre:
        reservations = reservations.filter(statut=statut_filtre)

    return render(request, 'courses/mes_reservations.html', {
        'reservations': reservations, 'statut_filtre': statut_filtre
    })


@login_required
def detail_reservation(request, pk):
    reservation = get_object_or_404(Reservation, pk=pk)
    # Vérifier les droits
    user = request.user
    if not (user.is_admin or user.is_staff or reservation.eleve == user or
            (user.is_professeur and reservation.creneau.professeur.utilisateur == user)):
        messages.error(request, 'Accès refusé.')
        return redirect('mes_reservations')

    statut_form = None
    seance_form = None

    if user.is_professeur and reservation.creneau.professeur.utilisateur == user:
        statut_form = StatutReservationForm(request.POST or None, instance=reservation)
        try:
            seance = reservation.seance
            seance_form = SeanceForm(request.POST or None, instance=seance)
        except Seance.DoesNotExist:
            seance_form = SeanceForm(request.POST or None)

        if request.method == 'POST':
            action = request.POST.get('action')
            if action == 'statut' and statut_form.is_valid():
                old_statut = reservation.statut
                statut_form.save()
                if old_statut != reservation.statut:
                    Notification.objects.create(
                        destinataire=reservation.eleve,
                        titre=f'Réservation {reservation.get_statut_display()}',
                        message=f'Votre réservation du {reservation.date_seance} a été {reservation.get_statut_display().lower()}.',
                        type_notif='statut_reservation',
                        lien=f'/courses/reservations/{reservation.pk}/'
                    )
                messages.success(request, 'Statut mis à jour.')
                return redirect('detail_reservation', pk=pk)
            elif action == 'seance' and seance_form.is_valid():
                seance = seance_form.save(commit=False)
                seance.reservation = reservation
                seance.save()
                messages.success(request, 'Séance enregistrée.')
                return redirect('detail_reservation', pk=pk)

    try:
        seance = reservation.seance
    except Seance.DoesNotExist:
        seance = None

    return render(request, 'courses/detail_reservation.html', {
        'reservation': reservation, 'statut_form': statut_form,
        'seance_form': seance_form, 'seance': seance
    })


@login_required
def annuler_reservation(request, pk):
    reservation = get_object_or_404(Reservation, pk=pk)
    if not (reservation.eleve == request.user or request.user.is_admin):
        return redirect('mes_reservations')
    if request.method == 'POST':
        reservation.statut = 'annule'
        reservation.save()
        Notification.objects.create(
            destinataire=reservation.creneau.professeur.utilisateur,
            titre='Réservation annulée',
            message=f'{reservation.eleve.get_full_name()} a annulé la réservation du {reservation.date_seance}.',
            type_notif='annulation',
            lien=f'/courses/reservations/{reservation.pk}/'
        )
        messages.success(request, 'Réservation annulée.')
        return redirect('mes_reservations')
    return render(request, 'courses/confirmer_suppression.html', {'objet': reservation, 'type': 'réservation'})


@login_required
def planning(request):
    """Vue calendrier du planning"""
    user = request.user
    if user.is_professeur:
        reservations = Reservation.objects.filter(
            creneau__professeur=user.profil_professeur
        ).select_related('eleve', 'cours__matiere')
        creneaux = CreneauDisponible.objects.filter(professeur=user.profil_professeur)
    elif user.is_eleve:
        reservations = Reservation.objects.filter(eleve=user).select_related(
            'creneau__professeur__utilisateur', 'cours__matiere')
        creneaux = None
    else:
        reservations = Reservation.objects.all().select_related(
            'eleve', 'creneau__professeur__utilisateur', 'cours__matiere')
        creneaux = None

    # Préparer données JSON pour FullCalendar
    import json
    events = []
    colors = {'en_attente': '#ffc107', 'confirme': '#198754', 'annule': '#dc3545', 'termine': '#6c757d'}
    for r in reservations:
        events.append({
            'id': r.pk,
            'title': f"{r.cours.matiere.nom if r.cours else 'Cours'} - {r.eleve.get_full_name() if user.is_professeur else r.creneau.professeur.utilisateur.get_full_name()}",
            'start': f"{r.date_seance}T{r.heure_debut}",
            'end': f"{r.date_seance}T{r.heure_fin}",
            'backgroundColor': colors.get(r.statut, '#0d6efd'),
            'url': f'/courses/reservations/{r.pk}/',
            'extendedProps': {'statut': r.statut}
        })

    return render(request, 'courses/planning.html', {
        'events_json': json.dumps(events),
        'reservations': reservations,
        'creneaux': creneaux,
    })
