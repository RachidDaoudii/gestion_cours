#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════╗
║     EduPrivé — Script d'installation et de lancement    ║
║     Usage: python setup.py                              ║
╚══════════════════════════════════════════════════════════╝
"""

import subprocess
import sys
import os
import time
import re

# ─── Couleurs terminal ────────────────────────────────────
GREEN  = "\033[92m"
YELLOW = "\033[93m"
RED    = "\033[91m"
BLUE   = "\033[94m"
CYAN   = "\033[96m"
BOLD   = "\033[1m"
RESET  = "\033[0m"

def log(msg, color=RESET):       print(f"{color}{msg}{RESET}")
def ok(msg):                     print(f"{GREEN}  ✅ {msg}{RESET}")
def warn(msg):                   print(f"{YELLOW}  ⚠️  {msg}{RESET}")
def err(msg):                    print(f"{RED}  ❌ {msg}{RESET}")
def step(n, total, msg):         print(f"\n{BOLD}{BLUE}[{n}/{total}] {msg}{RESET}")
def separator():                 print(f"{CYAN}{'─' * 58}{RESET}")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SETTINGS  = os.path.join(BASE_DIR, "gestion_cours", "settings.py")
INIT_FILE = os.path.join(BASE_DIR, "gestion_cours", "__init__.py")
MANAGE    = os.path.join(BASE_DIR, "manage.py")
POPULATE  = os.path.join(BASE_DIR, "populate_db.py")
REQ_FILE  = os.path.join(BASE_DIR, "requirements.txt")
ENV_FILE  = os.path.join(BASE_DIR, ".env")
PYTHON    = sys.executable


# ─── Helpers ──────────────────────────────────────────────

def run(cmd, check=True, capture=False):
    return subprocess.run(
        cmd, shell=True, check=check,
        capture_output=capture, text=True,
        cwd=BASE_DIR
    )

def run_manage(args, check=True):
    return run(f'"{PYTHON}" "{MANAGE}" {args}', check=check)

def ask(prompt, default=""):
    display = f" [{default}]" if default else ""
    try:
        val = input(f"  {CYAN}→{RESET} {prompt}{display}: ").strip()
        return val if val else default
    except KeyboardInterrupt:
        print()
        sys.exit(0)

def ask_yes(prompt, default=True):
    hint = "O/n" if default else "o/N"
    try:
        val = input(f"  {CYAN}→{RESET} {prompt} [{hint}]: ").strip().lower()
        if not val:
            return default
        return val in ("o", "oui", "y", "yes")
    except KeyboardInterrupt:
        print()
        sys.exit(0)


# ─── Étapes ───────────────────────────────────────────────

def check_python():
    step(1, 6, "Vérification de Python")
    v = sys.version_info
    if v < (3, 10):
        err(f"Python 3.10+ requis (version actuelle : {v.major}.{v.minor})")
        sys.exit(1)
    ok(f"Python {v.major}.{v.minor}.{v.micro} détecté")
    if v >= (3, 14):
        warn("Python 3.14 — certains packages peuvent nécessiter --pre.")


def install_requirements():
    step(2, 6, "Installation des dépendances (pip)")

    # ── Installer python-dotenv et pymysql en priorité ──
    run(f'"{PYTHON}" -m pip install --upgrade pip -q', check=False)
    run(f'"{PYTHON}" -m pip install python-dotenv pymysql -q', check=False)

    # Maintenant on peut importer dotenv en toute sécurité
    try:
        from dotenv import load_dotenv
        load_dotenv(ENV_FILE)
        ok("python-dotenv chargé")
    except ImportError:
        warn("python-dotenv non disponible — variables .env non chargées")

    if not os.path.exists(REQ_FILE):
        warn("requirements.txt introuvable — étape ignorée")
        return

    log(f"  Fichier : {REQ_FILE}", YELLOW)
    v = sys.version_info
    pre_flag = "--pre" if v >= (3, 14) else ""
    result = run(f'"{PYTHON}" -m pip install {pre_flag} -r "{REQ_FILE}"', check=False)
    if result.returncode != 0:
        err("L'installation a échoué.")
        warn("Essayez manuellement : pip install -r requirements.txt")
        if not ask_yes("Continuer quand même ?", default=False):
            sys.exit(1)
    else:
        ok("Toutes les dépendances sont installées")


def patch_init_pymysql():
    """Injecte le patch pymysql dans gestion_cours/__init__.py."""
    patch = "import pymysql\npymysql.install_as_MySQLdb()\n"
    content = ""
    if os.path.exists(INIT_FILE):
        with open(INIT_FILE, "r", encoding="utf-8") as f:
            content = f.read()
    if "pymysql" not in content:
        with open(INIT_FILE, "w", encoding="utf-8") as f:
            f.write(patch + content)
        ok("Patch pymysql ajouté dans gestion_cours/__init__.py")
    else:
        ok("Patch pymysql déjà présent dans __init__.py")


def write_env(db_engine, db_name, db_user="", db_password="",
              db_host="localhost", db_port="3306"):
    """Écrit / met à jour le fichier .env."""
    lines = [
        "# Django\n",
        f"SECRET_KEY={os.environ.get('SECRET_KEY', 'django-insecure-change-this-in-production-xyz123abc456')}\n",
        "DEBUG=True\n",
        "ALLOWED_HOSTS=*\n",
        "\n# Database\n",
        f"DB_ENGINE={db_engine}\n",
        f"DB_NAME={db_name}\n",
    ]
    if "mysql" in db_engine:
        lines += [
            f"DB_USER={db_user}\n",
            f"DB_PASSWORD={db_password}\n",
            f"DB_HOST={db_host}\n",
            f"DB_PORT={db_port}\n",
        ]
    lines += [
        "\n# Email\n",
        "EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend\n",
    ]
    with open(ENV_FILE, "w", encoding="utf-8") as f:
        f.writelines(lines)
    ok(f".env écrit : {ENV_FILE}")


def patch_settings_dotenv():
    """
    S'assure que settings.py lit les variables depuis .env
    et que le bloc DATABASES utilise os.environ.
    """
    if not os.path.exists(SETTINGS):
        err(f"settings.py introuvable : {SETTINGS}")
        sys.exit(1)

    with open(SETTINGS, "r", encoding="utf-8") as f:
        content = f.read()

    # ── Ajouter l'import dotenv en haut si absent ──
    dotenv_header = (
        "import os\n"
        "from dotenv import load_dotenv\n"
        "load_dotenv()\n"
    )
    if "load_dotenv" not in content:
        content = dotenv_header + content
        ok("Import dotenv ajouté dans settings.py")

    # ── Remplacer le bloc DATABASES ──
    db_block = """DATABASES = {
    'default': {
        'ENGINE': os.environ.get('DB_ENGINE', 'django.db.backends.sqlite3'),
        'NAME': os.environ.get('DB_NAME', str(BASE_DIR / 'db.sqlite3'))
              if os.environ.get('DB_ENGINE', '').endswith('mysql')
              else BASE_DIR / os.environ.get('DB_NAME', 'db.sqlite3'),
        'USER':     os.environ.get('DB_USER', ''),
        'PASSWORD': os.environ.get('DB_PASSWORD', ''),
        'HOST':     os.environ.get('DB_HOST', 'localhost'),
        'PORT':     os.environ.get('DB_PORT', '3306'),
        'OPTIONS': (
            {'charset': 'utf8mb4',
             'init_command': "SET sql_mode='STRICT_TRANS_TABLES'"}
            if os.environ.get('DB_ENGINE', '').endswith('mysql') else {}
        ),
    }
}"""
    content = re.sub(
        r"DATABASES\s*=\s*\{.*?\n\}",
        db_block,
        content,
        flags=re.DOTALL
    )

    with open(SETTINGS, "w", encoding="utf-8") as f:
        f.write(content)
    ok("settings.py mis à jour pour lire depuis .env")


def configure_database():
    step(3, 6, "Configuration de la base de données")

    log("  Choisissez le moteur de base de données :", BOLD)
    log("    1) MySQL  (recommandé pour la production)")
    log("    2) SQLite (recommandé pour les tests rapides)")

    choix = ask("Votre choix", "2")

    if choix == "1":
        log("\n  Configuration MySQL :", BOLD)
        db_name = ask("Nom de la base",    "gestion_cours_db")
        db_user = ask("Utilisateur MySQL", "root")
        db_pass = ask("Mot de passe MySQL", "")
        db_host = ask("Hôte",   "localhost")
        db_port = ask("Port",   "3306")

        # Patch pymysql pour Python 3.14+
        patch_init_pymysql()

        write_env("django.db.backends.mysql",
                  db_name, db_user, db_pass, db_host, db_port)
        patch_settings_dotenv()
        ok(f"MySQL configuré : {db_user}@{db_host}/{db_name}")

        if ask_yes("Créer la base de données MySQL automatiquement ?"):
            sql = (
                f"CREATE DATABASE IF NOT EXISTS {db_name} "
                f"CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
            )
            pwd_flag = f"-p{db_pass}" if db_pass else ""
            mysql_cmd = f'mysql -u {db_user} {pwd_flag} -e "{sql}" -h {db_host} -P {db_port}'
            r = run(mysql_cmd, check=False)
            if r.returncode == 0:
                ok(f"Base '{db_name}' créée avec succès")
            else:
                warn("Impossible de créer la BDD automatiquement.")
                warn(f"Créez-la manuellement : {sql}")
    else:
        write_env("django.db.backends.sqlite3", "db.sqlite3")
        patch_settings_dotenv()
        ok("SQLite configuré (fichier db.sqlite3)")


def run_migrations():
    step(4, 6, "Migrations de la base de données")

    log("  makemigrations...", YELLOW)
    r = run_manage("makemigrations", check=False)
    if r.returncode != 0:
        err("makemigrations a échoué")
        sys.exit(1)
    ok("Migrations générées")

    log("  migrate...", YELLOW)
    r = run_manage("migrate", check=False)
    if r.returncode != 0:
        err("migrate a échoué — vérifiez la connexion à la base de données")
        sys.exit(1)
    ok("Base de données migrée")


def populate_database():
    step(5, 6, "Données de test")

    if not os.path.exists(POPULATE):
        warn("populate_db.py introuvable — étape ignorée")
        return

    if ask_yes("Peupler la base avec des données de démonstration ?", default=True):
        log("  Création des utilisateurs, matières, cours, créneaux...", YELLOW)
        r = run(f'"{PYTHON}" "{POPULATE}"', check=False)
        if r.returncode == 0:
            ok("Base de données peuplée avec succès")
        else:
            warn("Le script de peuplement a rencontré une erreur (non bloquant)")
    else:
        warn("Peuplement ignoré — créez un superuser avec :")
        log("     python manage.py createsuperuser", CYAN)


def launch_server():
    step(6, 6, "Lancement du serveur Django")

    port = ask("Port du serveur", "8000")

    separator()
    log(f"""
{BOLD}{GREEN}  ✅ EduPrivé est prêt !{RESET}

  {BOLD}URL locale :{RESET}          http://127.0.0.1:{port}/
  {BOLD}Admin Django :{RESET}        http://127.0.0.1:{port}/admin/

  {BOLD}Comptes de test :{RESET}
    admin        / admin123
    prof_martin  / prof123
    eleve_alice  / eleve123

  {YELLOW}Appuyez sur Ctrl+C pour arrêter le serveur.{RESET}
""")
    separator()
    time.sleep(1)

    try:
        run_manage(f"runserver 0.0.0.0:{port}")
    except KeyboardInterrupt:
        print()
        log("\n  Serveur arrêté. À bientôt !", GREEN)


# ─── Point d'entrée ───────────────────────────────────────

def main():
    separator()
    log(f"""
{BOLD}{CYAN}  ╔══════════════════════════════════════════════╗
  ║  🎓  EduPrivé — Setup & Lancement           ║
  ║      Système de Gestion des Cours Particuliers ║
  ╚══════════════════════════════════════════════╝{RESET}
""")
    separator()

    try:
        check_python()
        install_requirements()   # installe dotenv + pymysql en premier
        configure_database()
        run_migrations()
        populate_database()
        launch_server()
    except KeyboardInterrupt:
        print()
        log("\n  Installation annulée.", YELLOW)
        sys.exit(0)
    except SystemExit:
        raise
    except Exception as e:
        err(f"Erreur inattendue : {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
