from django.urls import path
from .views import *

urlpatterns = [
    path('report/', cloturer_journee, name='report'),
    path('history/', historique, name='history'),
    path('notification/<int:id>/', not_data, name='not_data'),
    path('login/', login_user, name='login'),
    path('logout/', logout_user, name='logout'),
    path('profile/<int:id>/', profile_id, name='profile'),
    path('delete/<int:id>/', delete_user, name='delete_user'),
    path('change_password/', change_password, name='change_password'),
    path('users/', all_user, name='users'),
    path('forget_password/', forget_password, name='forget_password'),
    path('read_all/', read_all, name='read_all'),
]