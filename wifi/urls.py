from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name="home"),
    path('home/', views.home, name="home"),
    path('plans/', views.plans, name="plans"),
    path('help/', views.help_page, name="help"),
    path('api/network-status/', views.check_connection),
    path('buy/', views.buy_package, name="buy"), 
]