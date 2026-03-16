from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from .models import Notification


@login_required
def liste_notifications(request):
    notifications = Notification.objects.filter(destinataire=request.user)
    # Marquer comme lues
    notifications.filter(lue=False).update(lue=True)
    return render(request, 'notifications/liste.html', {'notifications': notifications})


@login_required
def marquer_lu(request, pk):
    notif = get_object_or_404(Notification, pk=pk, destinataire=request.user)
    notif.lue = True
    notif.save()
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'status': 'ok'})
    return redirect('liste_notifications')


@login_required
def supprimer_notification(request, pk):
    notif = get_object_or_404(Notification, pk=pk, destinataire=request.user)
    if request.method == 'POST':
        notif.delete()
    return redirect('liste_notifications')


@login_required
def marquer_toutes_lues(request):
    Notification.objects.filter(destinataire=request.user, lue=False).update(lue=True)
    return redirect('liste_notifications')
