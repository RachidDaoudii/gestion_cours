from django.db import models
from django.utils import timezone
from accounts.models import ProfilProfesseur, CustomUser, Matiere


class Cours(models.Model):
    TYPE_CHOICES = [
        ('individuel', 'Cours individuel'),
        ('groupe', 'Cours en groupe'),
        ('en_ligne', 'Cours en ligne'),
        ('domicile', 'À domicile'),
    ]
    professeur = models.ForeignKey(ProfilProfesseur, on_delete=models.CASCADE, related_name='cours')
    matiere = models.ForeignKey(Matiere, on_delete=models.CASCADE)
    titre = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    type_cours = models.CharField(max_length=20, choices=TYPE_CHOICES, default='individuel')
    tarif = models.DecimalField(max_digits=8, decimal_places=2)
    duree_minutes = models.PositiveIntegerField(default=60)
    niveau_cible = models.CharField(max_length=100, blank=True)
    actif = models.BooleanField(default=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.titre} - {self.professeur.utilisateur.get_full_name()}"

    class Meta:
        verbose_name = "Cours"
        verbose_name_plural = "Cours"
        ordering = ['-date_creation']


class CreneauDisponible(models.Model):
    JOUR_CHOICES = [
        (0, 'Lundi'), (1, 'Mardi'), (2, 'Mercredi'), (3, 'Jeudi'),
        (4, 'Vendredi'), (5, 'Samedi'), (6, 'Dimanche'),
    ]
    professeur = models.ForeignKey(ProfilProfesseur, on_delete=models.CASCADE, related_name='creneaux')
    jour = models.IntegerField(choices=JOUR_CHOICES)
    heure_debut = models.TimeField()
    heure_fin = models.TimeField()
    est_disponible = models.BooleanField(default=True)
    recurrent = models.BooleanField(default=True, help_text="Créneau récurrent chaque semaine")
    date_specifique = models.DateField(null=True, blank=True, help_text="Pour créneaux ponctuels")

    def __str__(self):
        return f"{self.get_jour_display()} {self.heure_debut}-{self.heure_fin} ({self.professeur.utilisateur.get_full_name()})"

    class Meta:
        verbose_name = "Créneau disponible"
        verbose_name_plural = "Créneaux disponibles"
        ordering = ['jour', 'heure_debut']


class Reservation(models.Model):
    STATUT_CHOICES = [
        ('en_attente', 'En attente'),
        ('confirme', 'Confirmé'),
        ('annule', 'Annulé'),
        ('termine', 'Terminé'),
    ]
    eleve = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='reservations')
    creneau = models.ForeignKey(CreneauDisponible, on_delete=models.CASCADE, related_name='reservations')
    cours = models.ForeignKey(Cours, on_delete=models.SET_NULL, null=True, blank=True)
    date_seance = models.DateField()
    heure_debut = models.TimeField()
    heure_fin = models.TimeField()
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='en_attente')
    notes_eleve = models.TextField(blank=True)
    notes_professeur = models.TextField(blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.eleve.get_full_name()} - {self.date_seance} {self.heure_debut}"

    class Meta:
        verbose_name = "Réservation"
        verbose_name_plural = "Réservations"
        ordering = ['-date_seance', '-heure_debut']


class Seance(models.Model):
    reservation = models.OneToOneField(Reservation, on_delete=models.CASCADE, related_name='seance')
    realise = models.BooleanField(default=False)
    date_realisation = models.DateTimeField(null=True, blank=True)
    compte_rendu = models.TextField(blank=True)
    travail_effectue = models.TextField(blank=True)
    devoirs = models.TextField(blank=True)
    progression = models.IntegerField(default=0, help_text="Progression 0-100")

    def __str__(self):
        return f"Séance {self.reservation}"

    class Meta:
        verbose_name = "Séance"
        verbose_name_plural = "Séances"
