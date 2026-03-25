"""
URL configuration for network-route-optimizer project.
"""
from django.urls import path, include

urlpatterns = [
    path('', include('routes.urls')),
]
