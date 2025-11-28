from django.contrib import admin
from .models import Estimation, LoginHistory

@admin.register(Estimation)
class EstimationAdmin(admin.ModelAdmin):
    list_display = ('id', 'utilisateur', 'type', 'ville', 'superficie', 'prediction')
    list_filter = ('type', 'ville')
    search_fields = ('ville', 'type', 'utilisateur__username')
    ordering = ('-id',)

@admin.register(LoginHistory)
class LoginHistoryAdmin(admin.ModelAdmin):
    list_display = ('user', 'ip_address', 'timestamp')



    

