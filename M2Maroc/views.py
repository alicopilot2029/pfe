from django.shortcuts import render
import numpy as np
from .models import *
import joblib
from joblib import load
import os
from .models import Estimation
import openpyxl
from django.template.loader import get_template
from xhtml2pdf import pisa
from django.http import HttpResponse
from django.conf import settings
from django.templatetags.static import static
from django.shortcuts import redirect
from django.db.models import Q
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from .forms import InscriptionForm
from django.contrib.auth import logout
from django.contrib.auth.views import LoginView
from django.contrib.auth.models import Group
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.utils import timezone

# Dictionnaire pour mapper les villes à leurs codes

dico_ville = {"agadir": 0,"alhoceima": 1,"benguerir": 2,"benimellal": 3,"benslimane": 4,"bouskoura": 5,"bouznika": 6,"casablanca": 7,"eljadida": 8,
                 "errachidia": 9,"fes": 10,"kenitra": 11,"khouribga": 12,"marrakech": 13,"mohammedia": 14,"nador": 15,"oualidia": 16,"oujda": 17,
                 "rabat": 18,"sale": 19,"settat": 20,"skhirat": 21,"tanger": 22,"temara": 23,"tetouan": 24,"zemamra": 25}

type_mapping = {"0": "appartement", "1": "villa"}
villecode_to_ville = {v: k for k, v in dico_ville.items()}
   



# Create your views here.
def index(request):
    return render(request, 'index.html')

def carte_view(request):
    return render(request, 'carte.html')



@login_required
def estimer_bien_view(request):
    if request.method == 'POST':
        
        type = request.POST.get('type')
        ville_name = request.POST.get('ville', '').lower()
        ville = dico_ville.get(ville_name, 0)  # Default to 0 if not found
        superficie_str = request.POST.get('superficie')
        chambres_str = request.POST.get('chambres')
        sdb_str = request.POST.get('sdb')
        
        try:
            superficie = float(superficie_str) if  superficie_str else 0        
            chambres = int(chambres_str) if chambres_str else 0
            sdb = int(sdb_str) if sdb_str else 0
        except ValueError:
            return render(request, 'estimer.html', {
                'error': "Veuillez remplir tous les champs numériques correctement."
            })

        garage = int(bool(request.POST.get('garage')))
        ascenseur = int(bool(request.POST.get('ascenseur')))
        piscine = int(bool(request.POST.get('piscine')))
        terrasse = int(bool(request.POST.get('terrasse')))

        if type == "0":
            model = joblib.load(os.path.join("Models", "model_appart.pkl"))
        else:
            model = joblib.load(os.path.join("Models", "model_villa.pkl"))

        X = np.array([[type, ville, superficie, chambres, sdb, garage, ascenseur, piscine, terrasse]])
        prediction = model.predict(X)[0] * 10000  # convertir en dirhams

        Estimation.objects.create(
            type=type_mapping.get(str(type), type),
            ville=ville_name,
            superficie=superficie,
            chambres=chambres,
            sdb=sdb,
            garage=bool(garage),
            ascenseur=bool(ascenseur),
            piscine=bool(piscine),
            terrasse=bool(terrasse),
            prediction=prediction,
            utilisateur=request.user,
        )

        return render(request, 'resultat.html', {
            'type': type_mapping.get(str(type), type),
            'ville': ville_name,
            'superficie': superficie,
            'chambres': chambres,
            'sdb': sdb,
            'garage': 'Oui' if garage else 'Non',
            'ascenseur': 'Oui' if ascenseur else 'Non',
            'piscine': 'Oui' if piscine else 'Non',
            'terrasse': 'Oui' if terrasse else 'Non',
            'prediction': round(prediction, 2)
        })

    return render(request, 'estimer.html')



#from django.contrib.auth.decorators import login_required

@login_required
def liste_estimations(request):
    query = request.GET.get('q', '')

    if request.method == 'POST':
        if 'delete_all' in request.POST:
            Estimation.objects.filter(utilisateur=request.user).delete()
        elif 'estimation_id' in request.POST:
            Estimation.objects.filter(id=request.POST['estimation_id'], utilisateur=request.user).delete()
        return redirect('liste_estimations')

    # Superuser = toutes les estimations, sinon seulement les siennes
    if request.user.is_superuser:
        estimations = Estimation.objects.all().order_by('-id')
    else:
        estimations = Estimation.objects.filter(utilisateur=request.user).order_by('-id')

    # Filtrage par recherche
    if query:
        estimations = estimations.filter(
            Q(type__icontains=query) |
            Q(ville__icontains=query)
        )

    # Pagination (10 par page)
    paginator = Paginator(estimations, 10)
    page_number = request.GET.get('page')
    estimations_page = paginator.get_page(page_number)

    return render(request, 'liste.html', {
        'estimations': estimations_page,
        'query': query,
    })




#pour les statistiques
from django.db.models import Avg, Count
from django.http import JsonResponse
@login_required
def statistiques_view(request):
    # Prix moyen + nombre d’estimations par ville
    data = (
        Estimation.objects
        .values('ville')
        .annotate(moyenne=Avg('prediction'), nb=Count('id'), superficie_moy=Avg('superficie'))
        .order_by('ville')
    )

    villes = [item['ville'].capitalize() for item in data]
    moyennes = [round(item['moyenne'], 2) for item in data]
    nb_estimations = [item['nb'] for item in data]
    superficies_moy = [round(item['superficie_moy'], 2) for item in data]

  
    return render(request, 'statistiques.html', {
        'villes': villes,
        'moyennes': moyennes,
        'nb_estimations': nb_estimations,
        'superficies_moy': superficies_moy,
        
    })

#export csv des estimations
def export_estimations_excel(request):
    estimations = Estimation.objects.all()

    # Créer un classeur Excel
    workbook = openpyxl.Workbook()
    sheet = workbook.active
    sheet.title = "Estimations"

    # En-têtes
    headers = [
        'Type', 'Ville', 'Superficie m²', 'Chambres', 'SDB',
        'Garage', 'Ascenseur', 'Piscine', 'Terrasse', 'Prix estimé (DH)'
    ]
    sheet.append(headers)

    # Données
    for est in estimations:
        sheet.append([
            est.type,
            est.ville,
            est.superficie,
            est.chambres,
            est.sdb,
            "Oui" if est.garage else "Non",
            "Oui" if est.ascenseur else "Non",
            "Oui" if est.piscine else "Non",
            "Oui" if est.terrasse else "Non",
            round(est.prediction, 2)
        ])

    # Réponse HTTP avec le fichier Excel
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename=estimations.xlsx'

    workbook.save(response)
    return response


#export pdf des estimations
def export_estimations_pdf(request):
    estimations = Estimation.objects.all()
    template_path = 'pdf_template.html'
    context = {
        'estimations': estimations,
        'request': request,  # nécessaire pour l’URL absolue
    }

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="estimations.pdf"'

    template = get_template(template_path)
    html = template.render(context)

    pisa_status = pisa.CreatePDF(html, dest=response)

    if pisa_status.err:
        return HttpResponse('Erreur lors de la génération du PDF', status=500)
    
    return response

#pour supprimer


def inscription_view(request):
    if request.method == 'POST':
        form = InscriptionForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Inscription réussie. Connectez-vous.")
            return redirect('login')  # Tu peux créer une vue de connexion aussi
    else:
        form = InscriptionForm()
    return render(request, 'inscription.html', {'form': form})

def deconnexion_view(request):
    logout(request)
    return redirect('login')  # Redirige vers la page de connexion après déconnexion


class CustomLoginView(LoginView):
    template_name = 'login.html'  # ton template
    redirect_authenticated_user = True  # Redirige l'utilisateur s'il est déjà connecté

    def form_valid(self, form):
        remember_me = self.request.POST.get('remember_me')
        if not remember_me:
            # La session expirera à la fermeture du navigateur
            self.request.session.set_expiry(0)
        else:
            # Garder l'utilisateur connecté (par défaut : 2 semaines = 1209600 secondes)
            self.request.session.set_expiry(1209600)
        return super().form_valid(form)

def inscription(request):
    if request.method == "POST":
        form = InscriptionForm(request.POST)
        if form.is_valid():
            user = form.save()
            groupe_utilisateur = Group.objects.get(name='clients')
            user.groups.add(groupe_utilisateur)
            return redirect('login')
    else:
        form = InscriptionForm()
    return render(request, 'inscription.html', {'form': form})


