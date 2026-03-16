from django.contrib import admin
from .models import Cours, CreneauDisponible, Reservation, Seance


@admin.register(Cours)
class CoursAdmin(admin.ModelAdmin):
    list_display = ['titre', 'professeur', 'matiere', 'type_cours', 'tarif', 'actif']
    list_filter = ['type_cours', 'actif', 'matiere']
    search_fields = ['titre', 'professeur__utilisateur__last_name']


@admin.register(CreneauDisponible)
class CreneauAdmin(admin.ModelAdmin):
    list_display = ['professeur', 'get_jour_display', 'heure_debut', 'heure_fin', 'est_disponible']
    list_filter = ['jour', 'est_disponible']


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ['eleve', 'creneau', 'date_seance', 'statut', 'date_creation']
    list_filter = ['statut']
    search_fields = ['eleve__last_name', 'eleve__first_name']


@admin.register(Seance)
class SeanceAdmin(admin.ModelAdmin):
    list_display = ['reservation', 'realise', 'date_realisation', 'progression']
    list_filter = ['realise']
