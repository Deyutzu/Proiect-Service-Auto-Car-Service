from django.contrib import admin
from django.urls import path, include  # <--- Nu uita sa adaugi include aici!

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('service_api.urls')), # <--- Asta este linia noua
]