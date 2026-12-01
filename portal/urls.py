from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),

    path(
        'login/',
        auth_views.LoginView.as_view(
            template_name='portal/login.html'
        ),
        name='login'
    ),

    path(
        'logout/',
        auth_views.LogoutView.as_view(),
        name='logout'
    ),

    path(
        'create-deployment/',
        views.create_deployment,
        name='create_deployment'
    ),

    path(
        'deployment-details/<int:deployment_id>/',
        views.deployment_details,
        name='deployment_details'
    ),

    path(
        'update-status/<int:deployment_id>/',
        views.update_deployment_status,
        name='update_deployment_status'
    ),
]