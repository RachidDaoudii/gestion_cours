# 🎓 EduPrivé — Système de Gestion des Cours Particuliers

Application web Django complète pour la gestion des cours particuliers : professeurs, élèves, plannings, évaluations et notifications.

---

## 📋 Fonctionnalités

- **CRUD complet** : Utilisateurs (professeurs, élèves, administrateurs), cours, créneaux, évaluations
- **Réservation de créneaux** : Les élèves consultent les professeurs disponibles et réservent des créneaux
- **Planning interactif** : Calendrier FullCalendar avec vues mois/semaine/jour/liste
- **Suivi des séances** : Comptes rendus, travaux effectués, devoirs, progression
- **Évaluations** : Notes /20, appréciations, points forts/à améliorer + notation des professeurs (/5 étoiles)
- **Notifications automatiques** : Réservation, confirmation, annulation, évaluation
- **Interface responsive** : Bootstrap 5, adaptée mobile et desktop
- **Multi-rôles** : Dashboard adapté selon le rôle (admin, professeur, élève)

---

## 🛠️ Technologies

| Technologie | Version |
|-------------|---------|
| Python | 3.10+ |
| Django | 4.2.7 |
| MySQL | 8.0+ |
| Bootstrap | 5.3 |
| FullCalendar | 6.1.9 |
| Bootstrap Icons | 1.11 |

---

## 🚀 Installation

### 1. Cloner le projet
```bash
git clone <url-du-repo>
cd gestion_cours
```

### 2. Créer un environnement virtuel
```bash
python -m venv venv
source venv/bin/activate      # Linux/Mac
venv\Scripts\activate         # Windows
```

### 3. Installer les dépendances
```bash
pip install -r requirements.txt
```

> **Note** : Pour `mysqlclient`, vous aurez besoin des bibliothèques de développement MySQL :
> - Ubuntu/Debian : `sudo apt-get install python3-dev default-libmysqlclient-dev build-essential`
> - macOS : `brew install mysql-client pkg-config`
> - Windows : Télécharger depuis les wheels de mysqlclient

### 4. Configurer MySQL

```sql
CREATE DATABASE gestion_cours_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'cours_user'@'localhost' IDENTIFIED BY 'votre_mot_de_passe';
GRANT ALL PRIVILEGES ON gestion_cours_db.* TO 'cours_user'@'localhost';
FLUSH PRIVILEGES;
```

Modifier `gestion_cours/settings.py` :
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'gestion_cours_db',
        'USER': 'cours_user',
        'PASSWORD': 'votre_mot_de_passe',
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```

> **💡 Alternative SQLite** : Pour développement rapide, décommentez la configuration SQLite dans `settings.py`.

### 5. Appliquer les migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Peupler la base avec des données de test
```bash
python populate_db.py
```

### 7. Lancer le serveur
```bash
python manage.py runserver
```

Accéder à : **http://127.0.0.1:8000**

---

## 👤 Comptes de test

| Rôle | Nom d'utilisateur | Mot de passe |
|------|-------------------|--------------|
| Administrateur | `admin` | `admin123` |
| Professeur 1 | `prof_martin` | `prof123` |
| Professeur 2 | `prof_dupont` | `prof123` |
| Professeur 3 | `prof_bernard` | `prof123` |
| Élève 1 | `eleve_alice` | `eleve123` |
| Élève 2 | `eleve_bob` | `eleve123` |

Django Admin : **http://127.0.0.1:8000/admin/**

---

## 🏗️ Structure du projet

```
gestion_cours/
├── manage.py
├── populate_db.py          # Script de données de test
├── requirements.txt
├── README.md
├── gestion_cours/          # Configuration principale
│   ├── settings.py
│   └── urls.py
├── accounts/               # Gestion des utilisateurs
│   ├── models.py           # CustomUser, ProfilProfesseur, ProfilEleve, Matiere
│   ├── views.py            # Dashboard, profils, liste professeurs, admin users
│   ├── forms.py
│   └── urls.py
├── courses/                # Cours et réservations
│   ├── models.py           # Cours, CreneauDisponible, Reservation, Seance
│   ├── views.py            # CRUD cours, créneaux, réservations, planning
│   ├── forms.py
│   └── urls.py
├── evaluations/            # Système d'évaluation
│   ├── models.py           # Evaluation, EvaluationProfesseur
│   ├── views.py
│   └── urls.py
├── notifications/          # Système de notifications
│   ├── models.py           # Notification
│   ├── views.py
│   ├── context_processors.py
│   └── urls.py
├── static/
│   └── css/style.css       # Styles personnalisés
└── templates/              # Templates HTML
    ├── base.html
    ├── accounts/
    ├── courses/
    ├── evaluations/
    └── notifications/
```

---

## 🔄 Flux principal

```
Élève → Cherche professeur → Consulte créneaux → Réserve
          ↓
Professeur ← Reçoit notification ← Confirme/Refuse
          ↓
Séance → Rapport de séance → Évaluation de l'élève
          ↓
Élève ← Reçoit notification ← Note le professeur
```

---

## 📱 Vues principales par rôle

### Administrateur
- Dashboard avec statistiques globales
- Gestion de tous les utilisateurs (CRUD)
- Gestion des matières
- Vue de toutes les réservations et évaluations

### Professeur
- Dashboard avec ses stats (créneaux, réservations, élèves, note)
- Gestion de ses cours
- Gestion de ses créneaux horaires
- Gestion des réservations (accepter/refuser)
- Rédaction des rapports de séances
- Création des évaluations des élèves

### Élève
- Dashboard avec prochaines séances et évaluations
- Recherche et filtrage des professeurs
- Consultation des profils et créneaux
- Réservation de créneaux
- Consultation de ses évaluations
- Notation des professeurs

---

## ⚙️ Configuration avancée

### Emails (production)
```python
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'votre@email.com'
EMAIL_HOST_PASSWORD = 'votre_mot_de_passe'
```

### Variables d'environnement (production)
```bash
SECRET_KEY=votre-cle-secrete-longue-et-complexe
DEBUG=False
DB_PASSWORD=votre_mot_de_passe_db
ALLOWED_HOSTS=votre-domaine.com
```
