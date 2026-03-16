#!/usr/bin/env python
"""
Script pour peupler la base de données avec des données de test.
Lancez avec: python populate_db.py (après avoir configuré le settings)
Ou via: python manage.py shell < populate_db.py
"""
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'gestion_cours.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from accounts.models import CustomUser, Matiere, ProfilProfesseur, ProfilEleve
from courses.models import Cours, CreneauDisponible
from evaluations.models import Evaluation

print("Création des matières...")
matieres_data = [
    {'nom': 'Mathématiques', 'icone': '📐', 'couleur': '#0d6efd'},
    {'nom': 'Physique-Chimie', 'icone': '⚗️', 'couleur': '#6f42c1'},
    {'nom': 'Français', 'icone': '📝', 'couleur': '#e83e8c'},
    {'nom': 'Anglais', 'icone': '🇬🇧', 'couleur': '#20c997'},
    {'nom': 'Histoire-Géo', 'icone': '🌍', 'couleur': '#fd7e14'},
    {'nom': 'SVT', 'icone': '🧬', 'couleur': '#198754'},
    {'nom': 'Informatique', 'icone': '💻', 'couleur': '#0dcaf0'},
    {'nom': 'Espagnol', 'icone': '🇪🇸', 'couleur': '#dc3545'},
]
matieres = {}
for m in matieres_data:
    obj, _ = Matiere.objects.get_or_create(nom=m['nom'], defaults={'icone': m['icone'], 'couleur': m['couleur']})
    matieres[m['nom']] = obj

print("Création de l'administrateur...")
admin, created = CustomUser.objects.get_or_create(
    username='admin',
    defaults={'first_name': 'Admin', 'last_name': 'EduPrivé', 'email': 'admin@eduprive.fr',
              'role': 'admin', 'is_staff': True, 'is_superuser': True}
)
if created:
    admin.set_password('admin123')
    admin.save()

print("Création des professeurs...")
profs_data = [
    {'username': 'prof_martin', 'first_name': 'Marie', 'last_name': 'Martin',
     'email': 'marie.martin@example.com', 'telephone': '06 12 34 56 78',
     'matieres': ['Mathématiques', 'Physique-Chimie'], 'niveaux': 'lycee',
     'tarif': 35.00, 'experience': 8, 'diplome': 'Master Mathématiques - ENS Lyon',
     'bio': 'Professeure agrégée avec 8 ans d\'expérience, spécialisée en terminale et prépa.'},
    {'username': 'prof_dupont', 'first_name': 'Thomas', 'last_name': 'Dupont',
     'email': 'thomas.dupont@example.com', 'telephone': '06 98 76 54 32',
     'matieres': ['Français', 'Histoire-Géo'], 'niveaux': 'college',
     'tarif': 25.00, 'experience': 5, 'diplome': 'CAPES Lettres Modernes',
     'bio': 'Passionné de littérature et d\'histoire, j\'aide les collégiens à progresser.'},
    {'username': 'prof_bernard', 'first_name': 'Sophie', 'last_name': 'Bernard',
     'email': 'sophie.bernard@example.com', 'telephone': '07 11 22 33 44',
     'matieres': ['Anglais', 'Espagnol'], 'niveaux': 'tous',
     'tarif': 30.00, 'experience': 12, 'diplome': 'Master Langues Étrangères Appliquées',
     'bio': 'Native English speaker, méthode immersive pour progresser rapidement.'},
]

for pd in profs_data:
    user, created = CustomUser.objects.get_or_create(
        username=pd['username'],
        defaults={'first_name': pd['first_name'], 'last_name': pd['last_name'],
                  'email': pd['email'], 'telephone': pd['telephone'],
                  'role': 'professeur', 'bio': pd['bio']}
    )
    if created:
        user.set_password('prof123')
        user.save()
    
    profil, _ = ProfilProfesseur.objects.get_or_create(
        utilisateur=user,
        defaults={'niveaux': pd['niveaux'], 'tarif_horaire': pd['tarif'],
                  'experience_annees': pd['experience'], 'diplome': pd['diplome'],
                  'disponible': True}
    )
    for m_nom in pd['matieres']:
        if m_nom in matieres:
            profil.matieres.add(matieres[m_nom])
    
    # Créneaux
    from courses.models import CreneauDisponible
    creneaux_config = [(0, '09:00', '11:00'), (0, '14:00', '16:00'),
                       (2, '10:00', '12:00'), (4, '15:00', '17:00'), (5, '09:00', '12:00')]
    for jour, h_debut, h_fin in creneaux_config:
        CreneauDisponible.objects.get_or_create(
            professeur=profil, jour=jour,
            heure_debut=h_debut, heure_fin=h_fin,
            defaults={'est_disponible': True, 'recurrent': True}
        )
    
    # Cours
    for m_nom in pd['matieres']:
        if m_nom in matieres:
            Cours.objects.get_or_create(
                professeur=profil, matiere=matieres[m_nom],
                defaults={'titre': f'Cours de {m_nom} - {pd["niveaux"]}',
                          'description': f'Cours particulier de {m_nom} adapté au niveau {pd["niveaux"]}.',
                          'tarif': pd['tarif'], 'duree_minutes': 60,
                          'type_cours': 'individuel', 'actif': True}
            )

print("Création des élèves...")
eleves_data = [
    {'username': 'eleve_alice', 'first_name': 'Alice', 'last_name': 'Rousseau',
     'email': 'alice@example.com', 'niveau': 'terminale', 'ecole': 'Lycée Victor Hugo',
     'matieres': ['Mathématiques', 'Physique-Chimie']},
    {'username': 'eleve_bob', 'first_name': 'Bob', 'last_name': 'Laurent',
     'email': 'bob@example.com', 'niveau': '3eme', 'ecole': 'Collège Jean Moulin',
     'matieres': ['Français', 'Anglais']},
]
for ed in eleves_data:
    user, created = CustomUser.objects.get_or_create(
        username=ed['username'],
        defaults={'first_name': ed['first_name'], 'last_name': ed['last_name'],
                  'email': ed['email'], 'role': 'eleve'}
    )
    if created:
        user.set_password('eleve123')
        user.save()
    profil, _ = ProfilEleve.objects.get_or_create(
        utilisateur=user,
        defaults={'niveau': ed['niveau'], 'ecole': ed['ecole']}
    )
    for m_nom in ed['matieres']:
        if m_nom in matieres:
            profil.matieres_souhaitees.add(matieres[m_nom])

print("\n✅ Base de données peuplée avec succès !")
print("\n🔑 Comptes créés:")
print("   Admin:      admin / admin123")
print("   Professeur: prof_martin / prof123")
print("   Professeur: prof_dupont / prof123")
print("   Professeur: prof_bernard / prof123")
print("   Élève:      eleve_alice / eleve123")
print("   Élève:      eleve_bob / eleve123")
