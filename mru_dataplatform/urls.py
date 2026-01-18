"""
URL configuration for mru_dataplatform project.
"""
from django.contrib import admin
from django.urls import path
from app import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.dashboard, name='dashboard'),
    path('asset/<str:code>/', views.asset_detail, name='asset_detail'),
    path('comparison/', views.comparison, name='comparison'),
    path('statistics/', views.statistics, name='statistics'),
]