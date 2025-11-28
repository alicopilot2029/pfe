# monapp/signals.py
from django.contrib.auth.signals import user_logged_in
from django.dispatch import receiver
from django.utils.timezone import now
import logging
from .models import LoginHistory  # Assurez-vous d'avoir un modèle LoginHistory

@receiver(user_logged_in)
def log_user_login(sender, request, user, **kwargs):
    ip = get_client_ip(request)
    time = now()
    print(f"[INFO] {user.username} s'est connecté le {time} depuis {ip}")

    # Optionnel : enregistrer dans un modèle custom si tu veux une base de données
    LoginHistory.objects.create(user=user, ip_address=ip, timestamp=now())

def get_client_ip(request):
    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    if x_forwarded_for:
        return x_forwarded_for.split(",")[0]
    return request.META.get("REMOTE_ADDR")

# LoginHistory.objects.create(user=user, ip_address=ip, timestamp=now())
