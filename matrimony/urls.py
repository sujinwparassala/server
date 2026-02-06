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
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from .views import index
from django.urls import path, re_path, reverse_lazy
from django.views.static import serve
from django.contrib.auth import views as auth_views
from django.contrib.auth import logout
from . import views


app_name = 'matrimony'

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', index, name='home'),              # HOME PAGE (landing page)
    #path('profiles/', include('profiles.urls')),
    #path('matrimony/', include('profiles.urls')),
    path('logout/', views.custom_logout_view, name='logout'),
    
    #path('matrimony/profiles/', include(('profiles.urls', 'profiles'), namespace='profiles')),
    #path('signup/', include(('signup.urls', 'signup'), namespace='matrimony_signup')),
    #path('accounts/', include('accounts.urls')),   # Change from '' to 'accounts/'
    #path('matrimony/', include('accounts.urls')),
    path('matrimony/', include(('accounts.urls', 'accounts'), namespace='matrimony')),
    path('real-estate/', include(('realestate.urls', 'realestate'), namespace='realestate')),
    path('admin/interest-report/', views.interest_report, name='interest_report'),


 






    path('reset-password/',
         auth_views.PasswordResetView.as_view(
             template_name='realestate/realestate-password_reset.html'
         ),
         name='password_reset'),

    path('reset-password/done/',
         auth_views.PasswordResetDoneView.as_view(
             template_name='realestate/realestate-password_reset_done.html'
         ),
         name='password_reset_done'),

    path('reset/<uidb64>/<token>/',
         auth_views.PasswordResetConfirmView.as_view(
             template_name='realestate/realestate-password_reset_confirm.html',
             success_url=reverse_lazy('password_reset_complete')
         ),
         name='password_reset_confirm'),

    path('reset/done/',
         auth_views.PasswordResetCompleteView.as_view(
             template_name='realestate/realestate-password_reset_complete.html'
         ),
         name='password_reset_complete'),


]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
if not settings.DEBUG:
    urlpatterns += [
        re_path(r'^media/(?P<path>.*)$', serve, {'document_root': settings.MEDIA_ROOT}),
        re_path(r'^static/(?P<path>.*)$', serve, {'document_root': settings.STATIC_ROOT}),
    ]



    

