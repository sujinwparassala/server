from django.shortcuts import render
from . import views
from django.shortcuts import redirect
from django.contrib.auth import logout 


def index(request):
    
    return render(request, 'index.html')

# profiles/views.py
 # <--- ADD THIS IMPORT

def custom_logout_view(request):
    logout(request)  # Now Python knows what 'logout' is
    return redirect('matrimony:login')

from django.contrib.admin.views.decorators import staff_member_required

@staff_member_required
def interest_report(request):
    # Get all users who have marked interest
    profiles = Profile.objects.prefetch_related('interested_profiles').all()
    return render(request, 'accounts/interest_report.html', {'profiles': profiles})










def chat_view(request, pk):
    profile = get_object_or_404(Profile, pk=pk)
    return render(request, 'accounts/chat.html', {'profile': profile})