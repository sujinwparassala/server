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
from django.urls import path
from . import views
from .views import login_view, logout_view,dashboard,matrimony_index, signup_view


app_name = 'accounts'
urlpatterns = [
    path('', matrimony_index, name='home'),           # ⭐ KEY LINE
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('matrimony-home/', matrimony_index, name='matrimony_home'),
    path('edit-profile/', views.edit_profile, name='edit_profile'),
    path('profile/<int:pk>/', views.profile_detail, name='profile_detail'),# 
    path('signup/', views.signup_view,name='signup'),
    path('pricing/', views.pricing_view, name='pricing'),
    path('interest/<int:pk>/', views.mark_interested, name='mark_interested'),
    path('admin/interest-report/', views.interest_report, name='interest_report'),
    path('notifications/', views.matrimony_notification, name='matrimony_notification'),
    path('upload-documents/', views.upload_documents, name='upload_documents'),
    path('chat/', views.chat_list, name='chat_list'),
    path('chat/<int:partner_id>/', views.chat_view, name='chat_view'),
    #path('send_message/<int:profile_id>/', views.send_message, name='send_message'),
    path('send_message/<int:profile_id>/', views.send_message, name='send_message'),
    

]
