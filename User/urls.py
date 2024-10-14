from django.urls import path
from .views import *

urlpatterns = [
    path('report/', cloturer_journee, name='report'),
    path('history/', historique, name='history'),
]