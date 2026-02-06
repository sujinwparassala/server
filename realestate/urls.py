"""
URL configuration for matrimony project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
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
from django.urls import path
from realestate import views
from django.contrib.auth import views as auth_views
from django.urls import path, reverse_lazy
app_name = 'realestate'
urlpatterns = [
    #path('admin/', admin.site.urls),
    path('', views.place,name='realestate_home'),
    
    path('signin/', views.signin, name='signin'),
    path('signup/', views.signup, name='signup'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('property/<int:id>/', views.detail, name='property_detail'),
    
    path('add/', views.add_property, name='add_property'),
    path('edit/<int:id>/', views.edit_property, name='edit_property'),
    path('logout/', views.realestate_logout, name='realestate_logout'),
    path('contact/', views.contact_view, name='contact'),
    path('plan/',views.building_plan, name='building_plan'),
    #path('profile/', views.realestate_profile, name='realestate_profile'),
    path("dashboard/realestate_profile/", views.realestate_profile, name="realestate_profile"),
    path('toggle-status/<int:id>/', views.toggle_property_status, name='toggle_status'),
    path('otp-request/', views.otp_request, name='otp_request'),
    path('otp-verify/<str:identifier>/', views.otp_verify, name='otp_verify'),
    path('inventory-report/', views.property_report, name='property_report'),
    path('property/<int:pk>/vote/<str:vote_type>/', views.property_vote, name='property_vote'),
    
    
    
   
    
]
