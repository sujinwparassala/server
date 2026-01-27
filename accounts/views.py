from django.shortcuts import render, redirect
from django.contrib import messages
from profiles.models import Profile
from django.contrib.auth import logout
from django.contrib.auth import login

def login_view(request):
    if request.method == 'POST':
        # Get data from the form (matches the 'name' attributes in your HTML)
        email_submitted = request.POST.get('email')
        dob_submitted = request.POST.get('dob')

        try:
            # 1. Search for the profile
            user_profile = Profile.objects.get(email=email_submitted, date_of_birth=dob_submitted)
            
            # 2. SUCCESS: Save ID in session
            request.session['profile_id'] = user_profile.id
            
            # 3. Check for 'next' (used by @login_required or manual redirects)
            next_url = request.GET.get('next')
            if next_url:
                return redirect(next_url)
                
            return redirect('dashboard')
            
        except Profile.DoesNotExist:
            # 4. FAILURE: Show Alert
            messages.error(request, "Invalid Email or Date of Birth")
            return render(request, 'accounts/login.html')

    return render(request, 'accounts/login.html')

# def dashboard(request):
#     # Security: check if profile_id exists in session
#     pid = request.session.get('profile_id')
#     if not pid:
#         return redirect('login_view')
        
    user_data = Profile.objects.get(id=pid)
    return render(request, 'accounts/dashboard.html', {'profile': user_data})


def logout_view(request):
    logout(request)
    return redirect('index')
from django.shortcuts import render, redirect, get_object_or_404
from profiles.models import Profile

def dashboard(request):
    # 1. Check if anyone is logged in
    pid = request.session.get('profile_id')
    if not pid:
        return redirect('login') # No session? Go back to login.

    # 2. Get ONLY the profile belonging to the logged-in ID
    # This prevents Arun from seeing Sujin's data
    user_data = get_object_or_404(Profile, id=pid)

    profiles = Profile.objects.exclude(
        gender=user_data.gender
    ).exclude(
        id=user_data.id
    )

     # 🔹 FILTER VALUES FROM REQUEST
    state = request.GET.get('state')
    district = request.GET.get('district')
    dob_year = request.GET.get('dob_year')

    if state:
        profiles = profiles.filter(state=state)

    if district:
        profiles = profiles.filter(district=district)

    if dob_year:
        profiles = profiles.filter(date_of_birth__year=dob_year)

    # 🔹 For dropdown values
    states = Profile.objects.values_list('state', flat=True).distinct()
    districts = Profile.objects.values_list('district', flat=True).distinct()
    dob_years = Profile.objects.dates('date_of_birth', 'year')
    
    return render(request, 'accounts/dashboard.html', {
        'profile': user_data,
        'profiles': profiles,
        'states': states,
        'districts': districts,
        'dob_years': dob_years,
    })


def logout_view(request):
    logout(request)        # This clears the Django Auth session
    request.session.flush() # This clears your custom profile_id session
    messages.info(request, "You have been logged out successfully.")
    return redirect('login')


def matrimony_index(request):
    return render(request, 'accounts/matrimony_index.html')
