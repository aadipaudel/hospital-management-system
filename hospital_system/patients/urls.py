from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.patient_dashboard, name='patient_dashboard'),
    path('profile/edit/', views.edit_profile, name='edit_patient_profile'),
    path('history/', views.my_history, name='patient_history'),
    path('list/', views.patient_list, name='patient_list'),
    path('<int:pk>/', views.patient_detail, name='patient_detail'),
]
