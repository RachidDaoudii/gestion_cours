from django.urls import path
from . import views

urlpatterns = [
    path('', views.liste_notifications, name='liste_notifications'),
    path('<int:pk>/lu/', views.marquer_lu, name='marquer_lu'),
    path('<int:pk>/supprimer/', views.supprimer_notification, name='supprimer_notification'),
    path('toutes-lues/', views.marquer_toutes_lues, name='marquer_toutes_lues'),
]
