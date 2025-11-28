from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Estimation

class InscriptionForm(UserCreationForm):
    email = forms.EmailField(required=True, label='Adresse Email')

    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]




