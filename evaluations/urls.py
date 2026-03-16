from django.urls import path
from . import views

urlpatterns = [
    path('', views.liste_evaluations, name='liste_evaluations'),
    path('creer/', views.creer_evaluation, name='creer_evaluation'),
    path('<int:pk>/', views.detail_evaluation, name='detail_evaluation'),
    path('<int:pk>/modifier/', views.modifier_evaluation, name='modifier_evaluation'),
    path('<int:pk>/supprimer/', views.supprimer_evaluation, name='supprimer_evaluation'),
    path('noter-prof/<int:prof_pk>/', views.noter_professeur, name='noter_professeur'),
]
