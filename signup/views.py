from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib import messages
from django.db import transaction
from profiles.models import Profile

def signup_view(request):
    if request.method == 'POST':
        # 1. Get the data from your modern HTML form
        email_data = request.POST.get('email')
        name_data = request.POST.get('name')
        dob_data = request.POST.get('dob')
        
        # 2. CREATE THE USER FIRST (The "House")
        # We check if they already exist so the page doesn't crash
        if User.objects.filter(username=email_data).exists():
            messages.error(request, "This email is already registered.")
            return render(request, 'accounts/signup.html')

        # Create the actual Django User object
        # We use email as the username and a placeholder password
        new_user = User.objects.create_user(
            username=email_data, 
            email=email_data,
            password=dob_data  # Using DOB as a default password for now
        )

        # 3. CREATE THE PROFILE (The "Furniture")
        # Now we link it to the 'new_user' we just created
        new_profile = Profile.objects.create(
            user=new_user,      # <--- This is the important link!
            email=email_data,
            full_name=name_data,
            date_of_birth=dob_data,
            gender=request.POST.get('gender'),
            religion=request.POST.get('religion'),
            caste=request.POST.get('caste'),
            education=request.POST.get('education'),
            profession=request.POST.get('profession'),
            country=request.POST.get('country'),
            state=request.POST.get('state'),
            district=request.POST.get('district'),
            height_cm=165,       # Default height since it's required in your model
            photo=request.FILES.get('photo')
        )

        # 4. LOG THEM IN
        request.session['profile_id'] = new_profile.id
        messages.success(request, "Registration Successful!")
        return redirect('dashboard')

    return render(request, 'accounts/signup.html')