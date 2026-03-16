from django.contrib import admin
from .models import Evaluation, EvaluationProfesseur


@admin.register(Evaluation)
class EvaluationAdmin(admin.ModelAdmin):
    list_display = ['eleve', 'professeur', 'matiere', 'note', 'appreciation', 'date_evaluation']
    list_filter = ['matiere', 'appreciation']
    search_fields = ['eleve__last_name', 'professeur__utilisateur__last_name']


@admin.register(EvaluationProfesseur)
class EvaluationProfesseurAdmin(admin.ModelAdmin):
    list_display = ['eleve', 'professeur', 'note', 'date_creation']
    list_filter = ['note']
