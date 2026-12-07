"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import include, path
from django.http import JsonResponse


def health(request):
    return JsonResponse({"status": "ok", "service": "bn2-workforce-prototype"})

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/v1/health', health),
    path('api/v1/auth/', include('accounts.urls')),
    path('api/v1/organisation/', include('organisation.urls')),
    path('api/v1/', include('employees.urls')),
    path('api/v1/recruitment/', include('recruitment.urls')),
    path('api/v1/', include('operations.public_urls')),
    path('api/v1/', include('platform_ops.public_urls')),
    path('api/v1/operations/', include('operations.urls')),
    path('api/v1/platform/', include('platform_ops.urls')),
]
