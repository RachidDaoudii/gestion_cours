def notifications_count(request):
    if request.user.is_authenticated:
        from .models import Notification
        count = Notification.objects.filter(destinataire=request.user, lue=False).count()
        recent = Notification.objects.filter(destinataire=request.user, lue=False)[:5]
        return {'notif_count': count, 'notif_recentes': recent}
    return {'notif_count': 0, 'notif_recentes': []}
