from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/social/', include('social.urls')), # Points all social tracking paths
]