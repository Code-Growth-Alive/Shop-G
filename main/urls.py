from django.contrib import admin
from django.urls import path, include
from Stock.views import home
from django.conf.urls.static import static
from main import settings

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home, name='home'),
    path('stock/', include('Stock.urls')),
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)