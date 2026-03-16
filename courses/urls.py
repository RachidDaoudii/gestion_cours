from django.urls import path
from . import views

urlpatterns = [
    path('', views.liste_cours, name='liste_cours'),
    path('creer/', views.creer_cours, name='creer_cours'),
    path('<int:pk>/modifier/', views.modifier_cours, name='modifier_cours'),
    path('<int:pk>/supprimer/', views.supprimer_cours, name='supprimer_cours'),
    # Créneaux
    path('creneaux/', views.mes_creneaux, name='mes_creneaux'),
    path('creneaux/creer/', views.creer_creneau, name='creer_creneau'),
    path('creneaux/<int:pk>/modifier/', views.modifier_creneau, name='modifier_creneau'),
    path('creneaux/<int:pk>/supprimer/', views.supprimer_creneau, name='supprimer_creneau'),
    # Réservations
    path('reserver/<int:creneau_pk>/', views.reserver_creneau, name='reserver_creneau'),
    path('reservations/', views.mes_reservations, name='mes_reservations'),
    path('reservations/<int:pk>/', views.detail_reservation, name='detail_reservation'),
    path('reservations/<int:pk>/annuler/', views.annuler_reservation, name='annuler_reservation'),
    # Planning
    path('planning/', views.planning, name='planning'),
]
