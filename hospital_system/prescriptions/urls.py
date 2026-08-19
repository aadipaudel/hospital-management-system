from django.urls import path
from . import views

urlpatterns = [
    path('create/<int:appointment_id>/', views.create_prescription, name='create_prescription'),
    path('<int:pk>/', views.prescription_detail, name='prescription_detail'),
]
