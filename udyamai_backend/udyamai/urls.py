from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include('accounts.urls')),
    path('api/ideas/', include('ideas.urls')),
    path('api/ventures/', include('ventures.urls')),
]
