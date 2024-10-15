from django.urls import path
from .views import *

urlpatterns = [
    path('report/', cloturer_journee, name='report'),
    path('history/', historique, name='history'),
    path('notification/<int:id>/', not_data, name='not_data'),
    path('login/', login_user, name='login'),
    path('logout/', logout_user, name='logout'),
    path('forget_password/', forget_password, name='forget_password'),
]