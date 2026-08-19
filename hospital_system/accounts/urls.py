from django.urls import path
from . import views

urlpatterns = [
    path('signup/', views.signup_patient, name='signup_patient'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('dashboard/admin/', views.admin_dashboard, name='admin_dashboard'),
    path('dashboard/admin/create-doctor/', views.create_doctor, name='create_doctor'),
]
