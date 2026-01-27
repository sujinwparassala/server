# from django.shortcuts import render
# from profiles.models import Profile
# import datetime
# from django.http import HttpResponse
# def hai(request):
#     message = '<h1>HELLO GOOD MORNING </h1>'
#     data = Profile.objects.all()
#     profile_data = {'profile_list':data}
#     return render(request,'template/index.html',context=profile_data)

# Create your views here.

# def display(request):
#     message = 'hi'
#     date = datetime.datetime.now()
#     hour = int(date.strftime('%H'))
#     data = matrimony_db.objects.all()
#     if hour<12:
#         message += 'good morning'
#     else:
#         message+= 'good evening'
#     name = "Sujin"
#     date_dict = {'display_date':date,'empname':name,'greeting':message}
#     return render(request,'template/index.html',context=date_dict)
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Profile
from django.contrib.auth.models import User






def hai(request):
    query = request.GET.get('name')
    
    if query:
        query = query.strip()
        # Filter profiles based on your model field 'full_name'
        profiles = Profile.objects.filter(full_name__icontains=query)
    else:
        profiles = Profile.objects.all()

    # Note: Removed 'template/' from path as Django looks in template folders by default
    return render(request, 'profiles/index.html', {
        'profile_list': profiles,
        'query': query
    })


def edit_profile(request):
    # 1. Manual Session Check (instead of @login_required)
    pid = request.session.get('profile_id')
    if not pid:
        return redirect('login')

    # 2. Get the profile
    profile = get_object_or_404(Profile, id=pid)

    if request.method == 'POST':
        # Update fields
        profile.full_name = request.POST.get('full_name')
        profile.religion = request.POST.get('religion')
        profile.caste = request.POST.get('caste')
        profile.profession = request.POST.get('profession')
        profile.location = request.POST.get('location')
        
        # Handle Height safely
        h = request.POST.get('height')
        if h:
            profile.height_cm = h
        
        # Handle Photo
        if request.FILES.get('photo'):
            profile.photo = request.FILES.get('photo')

        profile.save()
        messages.success(request, "Profile updated successfully!")
        return redirect('dashboard')

    return render(request, 'profiles/edit_profile.html', {'profile': profile})
def pricing_view(request):
    return render(request, 'profiles/pricing.html')

def profile_detail(request, profile_id):
    # Profile being viewed
    profile = get_object_or_404(Profile, id=profile_id)

    # Currently logged-in profile from session
    logged_in_profile = None
    pid = request.session.get('profile_id')  # your session-based login
    if pid:
        logged_in_profile = get_object_or_404(Profile, id=pid)

    return render(request, 'accounts/profile_detail.html', {
        'profile': profile,
        'logged_in_profile': logged_in_profile
    })

def mark_interested(request, profile_id):
    # 1. Check if user is logged in via session
    pid = request.session.get('profile_id')
    if not pid:
        messages.error(request, "Please login to mark interested")
        return redirect('login')

    if request.method == 'POST':
        target_profile = get_object_or_404(Profile, id=profile_id)
        user_profile = get_object_or_404(Profile, id=pid)

        if target_profile in user_profile.interested_profiles.all():
            messages.info(request, f"You already marked {target_profile.full_name} as Interested!")
        else:
            user_profile.interested_profiles.add(target_profile)
            messages.success(request, f"You marked {target_profile.full_name} as Interested!")

    return redirect('profile_detail', profile_id=profile_id)
