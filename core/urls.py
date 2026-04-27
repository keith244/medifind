from django.urls import path
from . import views

urlpatterns = [
    path('', views.landing, name='landing'),
    path('doctors/', views.doctor_list, name='doctors'),
    path('doctors/<int:pk>/', views.doctor_detail, name='doctor_detail'),
    path('doctors/<int:pk>/book/', views.book_appointment, name='book_appointment'),
    path('doctors/<int:pk>/review/', views.submit_review, name='submit_review'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('profile/', views.profile_view, name='profile'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('doctor/', views.doctor_dashboard, name='doctor_dashboard'),
    path('doctor/register/', views.doctor_register, name='doctor_register'),
    path('appointments/<int:pk>/cancel/', views.cancel_appointment, name='cancel_appointment'),
    path('appointments/<int:pk>/accept/', views.accept_appointment, name='accept_appointment'),
    path('appointments/<int:pk>/decline/', views.decline_appointment, name='decline_appointment'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
]
