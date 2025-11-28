from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
# Create your models here.



class Estimation(models.Model):
    type = models.CharField(max_length=20, default='Appartement')
    ville = models.CharField(max_length=100, default='Casablanca')
    superficie = models.FloatField(default=0.0)
    chambres = models.IntegerField(default=1)
    sdb = models.IntegerField(default=1)
    garage = models.BooleanField(default=False)
    ascenseur = models.BooleanField(default=False)
    piscine = models.BooleanField(default=False)
    terrasse = models.BooleanField(default=False)
    prediction = models.FloatField(default=0.0)
    utilisateur = models.ForeignKey(User, on_delete=models.CASCADE, related_name='estimation')
    

    

    def __str__(self):
        return f"{self.type} à {self.ville} - {self.prediction} DH"
    

#for users
class LoginHistory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    ip_address = models.GenericIPAddressField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.timestamp} - {self.ip_address}"
    
