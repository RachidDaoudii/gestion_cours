from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.connexion, name='login'),
    path('register/', views.inscription, name='register'),
    path('logout/', views.deconnexion, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('profil/', views.profil, name='profil'),
    path('professeurs/', views.liste_professeurs, name='liste_professeurs'),
    path('professeurs/<int:pk>/', views.detail_professeur, name='detail_professeur'),
    # Admin
    path('admin/utilisateurs/', views.admin_liste_utilisateurs, name='admin_utilisateurs'),
    path('admin/utilisateurs/creer/', views.admin_creer_utilisateur, name='admin_creer_utilisateur'),
    path('admin/utilisateurs/<int:pk>/modifier/', views.admin_modifier_utilisateur, name='modifier_utilisateur'),
    path('admin/utilisateurs/<int:pk>/supprimer/', views.admin_supprimer_utilisateur, name='supprimer_utilisateur'),
    path('admin/matieres/', views.liste_matieres, name='liste_matieres'),
    path('admin/matieres/creer/', views.creer_matiere, name='creer_matiere'),
    path('admin/matieres/<int:pk>/modifier/', views.modifier_matiere, name='modifier_matiere'),
    path('admin/matieres/<int:pk>/supprimer/', views.supprimer_matiere, name='supprimer_matiere'),
]
