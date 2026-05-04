from django.urls import path
from . import views

urlpatterns = [
    path('store/', views.store_template, name='store_template'),
    path('identify/', views.identify, name='identify'),
]
