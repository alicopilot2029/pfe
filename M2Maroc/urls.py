from django.urls import path
from . import views
from django.contrib.auth import views as auth_views
from .views import CustomLoginView


urlpatterns = [
    path('',views.index, name='index'),
    path('carte/', views.carte_view, name='carte'),
    
    path('estimer_bien/', views.estimer_bien_view, name='estimer_bien'),
    path('liste_estimations/', views.liste_estimations, name='liste_estimations'),
    path('statistiques/', views.statistiques_view, name='statistiques'),
    path('export_excel/', views.export_estimations_excel, name='export_excel'),
    path('export_pdf/', views.export_estimations_pdf, name='export_pdf'),
    path('inscription/', views.inscription_view, name='inscription'),
    path('connexion/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('logout/', views.deconnexion_view, name='logout'),
    path('login/', CustomLoginView.as_view(template_name='login.html'), name='login'),

]


