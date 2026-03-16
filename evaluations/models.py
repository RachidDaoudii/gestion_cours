from django.db import models
from accounts.models import CustomUser, ProfilProfesseur, Matiere


class Evaluation(models.Model):
    NOTE_CHOICES = [(i, str(i)) for i in range(1, 21)]
    APPRECIATION_CHOICES = [
        ('excellent', 'Excellent'),
        ('tres_bien', 'Très bien'),
        ('bien', 'Bien'),
        ('assez_bien', 'Assez bien'),
        ('passable', 'Passable'),
        ('insuffisant', 'Insuffisant'),
    ]

    eleve = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='evaluations', limit_choices_to={'role': 'eleve'})
    professeur = models.ForeignKey(ProfilProfesseur, on_delete=models.CASCADE, related_name='evaluations')
    matiere = models.ForeignKey(Matiere, on_delete=models.CASCADE)
    titre = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    note = models.IntegerField(choices=NOTE_CHOICES, null=True, blank=True)
    appreciation = models.CharField(max_length=20, choices=APPRECIATION_CHOICES, blank=True)
    commentaire = models.TextField(blank=True)
    points_forts = models.TextField(blank=True)
    points_ameliorer = models.TextField(blank=True)
    date_evaluation = models.DateField()
    date_creation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Éval. {self.eleve.get_full_name()} - {self.matiere} ({self.date_evaluation})"

    class Meta:
        verbose_name = "Évaluation"
        verbose_name_plural = "Évaluations"
        ordering = ['-date_evaluation']


class EvaluationProfesseur(models.Model):
    """Note donnée par un élève à un professeur"""
    eleve = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='notes_professeurs')
    professeur = models.ForeignKey(ProfilProfesseur, on_delete=models.CASCADE, related_name='notes_recues')
    note = models.IntegerField(choices=[(i, str(i)) for i in range(1, 6)])  # 1-5 étoiles
    commentaire = models.TextField(blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.eleve.get_full_name()} → Prof. {self.professeur.utilisateur.get_full_name()} ({self.note}/5)"

    class Meta:
        verbose_name = "Note Professeur"
        verbose_name_plural = "Notes Professeurs"
        unique_together = ['eleve', 'professeur']
        ordering = ['-date_creation']
