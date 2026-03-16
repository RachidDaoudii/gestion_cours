from django.db import models
from accounts.models import CustomUser


class Notification(models.Model):
    TYPE_CHOICES = [
        ('reservation', 'Réservation'),
        ('statut_reservation', 'Statut réservation'),
        ('annulation', 'Annulation'),
        ('evaluation', 'Évaluation'),
        ('rappel', 'Rappel'),
        ('info', 'Information'),
    ]
    destinataire = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='notifications')
    titre = models.CharField(max_length=200)
    message = models.TextField()
    type_notif = models.CharField(max_length=30, choices=TYPE_CHOICES, default='info')
    lue = models.BooleanField(default=False)
    lien = models.CharField(max_length=200, blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"[{self.type_notif}] {self.titre} → {self.destinataire.username}"

    class Meta:
        verbose_name = "Notification"
        verbose_name_plural = "Notifications"
        ordering = ['-date_creation']
