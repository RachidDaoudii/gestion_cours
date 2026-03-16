from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, ProfilProfesseur, ProfilEleve, Matiere


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'get_full_name', 'email', 'role', 'is_active', 'date_joined']
    list_filter = ['role', 'is_active']
    search_fields = ['username', 'first_name', 'last_name', 'email']
    fieldsets = UserAdmin.fieldsets + (
        ('Informations supplémentaires', {
            'fields': ('role', 'telephone', 'photo', 'date_naissance', 'adresse', 'bio')
        }),
    )


@admin.register(ProfilProfesseur)
class ProfilProfesseurAdmin(admin.ModelAdmin):
    list_display = ['utilisateur', 'niveaux', 'tarif_horaire', 'experience_annees', 'disponible', 'note_moyenne']
    list_filter = ['niveaux', 'disponible']
    filter_horizontal = ['matieres']


@admin.register(ProfilEleve)
class ProfilEleveAdmin(admin.ModelAdmin):
    list_display = ['utilisateur', 'niveau', 'ecole']
    list_filter = ['niveau']
    filter_horizontal = ['matieres_souhaitees']


@admin.register(Matiere)
class MatiereAdmin(admin.ModelAdmin):
    list_display = ['nom', 'icone', 'couleur']
    search_fields = ['nom']
