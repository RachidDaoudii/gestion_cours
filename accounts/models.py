from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils.translation import gettext_lazy as _


class CustomUser(AbstractUser):
    ROLE_CHOICES = [
        ('admin', 'Administrateur'),
        ('professeur', 'Professeur'),
        ('eleve', 'Élève'),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='eleve')
    telephone = models.CharField(max_length=20, blank=True)
    photo = models.ImageField(upload_to='photos/', blank=True, null=True)
    date_naissance = models.DateField(blank=True, null=True)
    adresse = models.TextField(blank=True)
    bio = models.TextField(blank=True)

    def __str__(self):
        return f"{self.get_full_name()} ({self.get_role_display()})"

    @property
    def is_admin(self):
        return self.role == 'admin'

    @property
    def is_professeur(self):
        return self.role == 'professeur'

    @property
    def is_eleve(self):
        return self.role == 'eleve'

    class Meta:
        verbose_name = "Utilisateur"
        verbose_name_plural = "Utilisateurs"


class Matiere(models.Model):
    nom = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    icone = models.CharField(max_length=50, default='📚')
    couleur = models.CharField(max_length=7, default='#007bff')

    def __str__(self):
        return self.nom

    class Meta:
        verbose_name = "Matière"
        verbose_name_plural = "Matières"
        ordering = ['nom']


class ProfilProfesseur(models.Model):
    NIVEAU_CHOICES = [
        ('primaire', 'Primaire'),
        ('college', 'Collège'),
        ('lycee', 'Lycée'),
        ('superieur', 'Supérieur'),
        ('tous', 'Tous niveaux'),
    ]
    utilisateur = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='profil_professeur')
    matieres = models.ManyToManyField(Matiere, blank=True, verbose_name="Matières enseignées")
    niveaux = models.CharField(max_length=20, choices=NIVEAU_CHOICES, default='tous')
    tarif_horaire = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    experience_annees = models.PositiveIntegerField(default=0)
    diplome = models.CharField(max_length=200, blank=True)
    disponible = models.BooleanField(default=True)
    note_moyenne = models.DecimalField(max_digits=3, decimal_places=2, default=0)
    nb_evaluations = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"Prof. {self.utilisateur.get_full_name()}"

    class Meta:
        verbose_name = "Profil Professeur"
        verbose_name_plural = "Profils Professeurs"


class ProfilEleve(models.Model):
    NIVEAU_CHOICES = [
        ('primaire', 'Primaire'),
        ('6eme', '6ème'),
        ('5eme', '5ème'),
        ('4eme', '4ème'),
        ('3eme', '3ème'),
        ('seconde', 'Seconde'),
        ('premiere', 'Première'),
        ('terminale', 'Terminale'),
        ('superieur', 'Supérieur'),
    ]
    utilisateur = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='profil_eleve')
    niveau = models.CharField(max_length=20, choices=NIVEAU_CHOICES, default='seconde')
    ecole = models.CharField(max_length=200, blank=True)
    matieres_souhaitees = models.ManyToManyField(Matiere, blank=True, verbose_name="Matières souhaitées")
    parent_nom = models.CharField(max_length=100, blank=True)
    parent_telephone = models.CharField(max_length=20, blank=True)
    parent_email = models.EmailField(blank=True)
    objectifs = models.TextField(blank=True)

    def __str__(self):
        return f"Élève {self.utilisateur.get_full_name()}"

    class Meta:
        verbose_name = "Profil Élève"
        verbose_name_plural = "Profils Élèves"
