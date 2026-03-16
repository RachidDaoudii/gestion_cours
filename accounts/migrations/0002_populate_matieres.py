from django.db import migrations


MATIERES = [
    ("Mathématiques",       "Algèbre, géométrie, analyse et statistiques",       "➕", "#0d6efd"),
    ("Physique-Chimie",     "Physique et chimie, sciences expérimentales",       "⚗️", "#6610f2"),
    ("Français",            "Grammaire, littérature, expression écrite",         "📝", "#d63384"),
    ("Anglais",             "Langue anglaise, oral et écrit",                    "🇬🇧", "#0dcaf0"),
    ("Histoire-Géographie", "Histoire, géographie et éducation civique",        "🌍", "#fd7e14"),
    ("SVT",                 "Sciences de la vie et de la Terre",                 "🌱", "#198754"),
    ("Informatique",        "Algorithmique, programmation et systèmes",          "💻", "#0d6efd"),
    ("Philosophie",         "Philosophie, logique et argumentation",             "🧠", "#6c757d"),
    ("Espagnol",            "Langue espagnole, oral et écrit",                   "🇪🇸", "#ffc107"),
    ("Arabe",               "Langue arabe, grammaire et expression",             "📖", "#20c997"),
    ("Économie",            "Sciences économiques et sociales",                  "📈", "#fd7e14"),
    ("Technologie",         "Technologie et sciences de l'ingénieur",            "🔧", "#495057"),
    ("Musique",             "Éducation musicale et solfège",                     "🎵", "#e83e8c"),
    ("Arts Plastiques",     "Dessin, peinture et arts visuels",                  "🎨", "#dc3545"),
    ("EPS",                 "Éducation physique et sportive",                    "⚽", "#28a745"),
]


def add_matieres(apps, schema_editor):
    Matiere = apps.get_model('accounts', 'Matiere')
    existing = set(Matiere.objects.values_list('nom', flat=True))
    to_create = [
        Matiere(nom=nom, description=desc, icone=icone, couleur=couleur)
        for nom, desc, icone, couleur in MATIERES
        if nom not in existing
    ]
    Matiere.objects.bulk_create(to_create)


def remove_matieres(apps, schema_editor):
    Matiere = apps.get_model('accounts', 'Matiere')
    Matiere.objects.filter(nom__in=[m[0] for m in MATIERES]).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(add_matieres, remove_matieres),
    ]
