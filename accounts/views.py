from django.shortcuts import render, redirect
from django.contrib import messages
from profiles.models import Profile , Message
from django.contrib.auth import logout
from django.contrib.auth import login
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from profiles.models import Profile
from datetime import date
from profiles.models import MatrimonyNotification, MatrimonyInterest
from django.contrib.auth.decorators import login_required
from datetime import date
from django.utils import timezone
from profiles.models import Profile
from django.db.models import Q
from django.contrib.auth import authenticate, login as auth_login, logout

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
                
            return redirect('matrimony:dashboard')
            
        except Profile.DoesNotExist:
            # 4. FAILURE: Show Alert
            messages.error(request, "Invalid Email or Date of Birth")
            return render(request, 'accounts/login.html')

    return render(request, 'accounts/login.html')






def logout_view(request):
    logout(request)
    return redirect('index')





#@login_required(login_url='matrimony:login')
def dashboard(request):
    pid = request.session.get('profile_id')
    profile = get_object_or_404(Profile, id=pid)
    
    
    #pid = request.session.get('profile_id')
    if not pid:
        return redirect('matrimony:login')

    user_data = get_object_or_404(Profile, id=pid)
    today = date.today()
    # Update last seen timestamp
    profile.last_seen = timezone.now()
    profile.save(update_fields=['last_seen'])

    # --- Available Matches Logic ---
    profiles_qs = Profile.objects.exclude(gender=user_data.gender).exclude(id=user_data.id)
    
    # Filter Logic
    state = request.GET.get('state')
    district = request.GET.get('district')
    dob_year = request.GET.get('dob_year')
    if state: profiles_qs = profiles_qs.filter(state=state)
    if district: profiles_qs = profiles_qs.filter(district=district)
    if dob_year: profiles_qs = profiles_qs.filter(date_of_birth__year=dob_year)

    profiles_qs = profiles_qs.order_by('-id')
    paginator = Paginator(profiles_qs, 12)
    page_obj = paginator.get_page(request.GET.get('page', 1))

    for p in page_obj:
        if p.date_of_birth:
            p.age = today.year - p.date_of_birth.year - ((today.month, today.day) < (p.date_of_birth.month, p.date_of_birth.day))
        else: p.age = "N/A"

    # --- FIXED INTERESTED PROFILES LOGIC ---
    interested_list = []
    if hasattr(user_data, 'interested_profiles'):
        interested_list = list(user_data.interested_profiles.all())
    
    if not interested_list:
        interests = MatrimonyInterest.objects.filter(from_profile=user_data).select_related('to_profile')
        interested_list = [i.to_profile for i in interests]

    # Calculate age for the interested profiles list
    for ip in interested_list:
        if ip.date_of_birth:
            ip.age = today.year - ip.date_of_birth.year - ((today.month, today.day) < (ip.date_of_birth.month, ip.date_of_birth.day))
        else: ip.age = "N/A"

    # --- PAGINATION FOR INTERESTED PROFILES ---
    # Set to 6 per page; uses 'int_page' parameter to avoid conflict with main pagination
    int_paginator = Paginator(interested_list, 3)
    int_page_number = request.GET.get('int_page', 1)
    interested_page_obj = int_paginator.get_page(int_page_number)

    # Meta Data
    states = Profile.objects.values_list('state', flat=True).distinct()
    districts = Profile.objects.values_list('district', flat=True).distinct()
    dob_years = Profile.objects.dates('date_of_birth', 'year')
    unread_notifications_count = MatrimonyNotification.objects.filter(to_profile=user_data, is_read=False).count()

    return render(request, 'accounts/dashboard.html', {
        'profile': user_data,
        'profiles': page_obj,
        'page_obj': page_obj,
        'states': states,
        'districts': districts,
        'dob_years': dob_years,
        'unread_notifications_count': unread_notifications_count,
        'interested_profiles': interested_page_obj,  # Now a paginated object
        'int_page_obj': interested_page_obj,        # Helper for template controls
    })




# from django.shortcuts import render, get_object_or_404, redirect
# from django.core.paginator import Paginator
# from datetime import date
# from profiles.models import Profile, MatrimonyInterest, MatrimonyNotification

# def dashboard(request):
#     pid = request.session.get('profile_id')
#     if not pid:
#         return redirect('matrimony:login')

#     user_data = get_object_or_404(Profile, id=pid)

#     # Filter available matches (opposite gender, exclude self)
#     profiles = Profile.objects.exclude(gender=user_data.gender).exclude(id=user_data.id)
#     state = request.GET.get('state')
#     district = request.GET.get('district')
#     dob_year = request.GET.get('dob_year')

#     if state:
#         profiles = profiles.filter(state=state)
#     if district:
#         profiles = profiles.filter(district=district)
#     if dob_year:
#         profiles = profiles.filter(date_of_birth__year=dob_year)

#     profiles = profiles.order_by('-id')
#     paginator = Paginator(profiles, 12)
#     page_number = request.GET.get('page', 1)
#     page_obj = paginator.get_page(page_number)

#     # Calculate age
#     today = date.today()
#     for p in page_obj:
#         if p.date_of_birth:
#             age = today.year - p.date_of_birth.year
#             if (today.month, today.day) < (p.date_of_birth.month, p.date_of_birth.day):
#                 age -= 1
#             p.age = age
#         else:
#             p.age = None

#     # Get profiles this user is interested in
#     interested_profiles_qs = MatrimonyInterest.objects.filter(from_profile=user_data).select_related('to_profile')
#     interested_profiles = []
#     for ip in interested_profiles_qs:
#         p = ip.to_profile
#         if p.date_of_birth:
#             age = today.year - p.date_of_birth.year
#             if (today.month, today.day) < (p.date_of_birth.month, p.date_of_birth.day):
#                 age -= 1
#             p.age = age
#         else:
#             p.age = None
#         interested_profiles.append(p)

#     # States, districts, years for filter dropdown
#     states = Profile.objects.values_list('state', flat=True).distinct()
#     districts = Profile.objects.values_list('district', flat=True).distinct()
#     dob_years = Profile.objects.dates('date_of_birth', 'year')

#     # Unread notifications
#     unread_notifications_count = MatrimonyNotification.objects.filter(to_profile=user_data, is_read=False).count()

#     return render(request, 'accounts/dashboard.html', {
#         'profile': user_data,
#         'profiles': page_obj,
#         'page_obj': page_obj,
#         'states': states,
#         'districts': districts,
#         'dob_years': dob_years,
#         'unread_notifications_count': unread_notifications_count,
#         'interested_profiles': interested_profiles,
#     })










def logout_view(request):
    logout(request)        # This clears the Django Auth session
    request.session.flush() # This clears your custom profile_id session
    messages.info(request, "You have been logged out successfully.")
    return redirect('accounts:login')


def matrimony_index(request):
    return render(request, 'accounts/matrimony-home.html')



# def edit_profile(request):
#     pid = request.session.get('profile_id')
#     profile = get_object_or_404(Profile, id=pid)

#     if request.method == 'POST':
#         # Matching names with HTML 'name' attributes
#         profile.full_name = request.POST.get('full_name')
#         profile.bio = request.POST.get('bio')
#         profile.religion = request.POST.get('religion')
#         profile.caste = request.POST.get('caste')
#         profile.height_cm = request.POST.get('height_cm')
#         profile.date_of_birth = request.POST.get('date_of_birth')
#         profile.education = request.POST.get('education')
#         profile.profession = request.POST.get('profession')
#         profile.mobile = request.POST.get('mobile')
#         profile.district = request.POST.get('district')

#         if request.FILES.get('photo'):
#             profile.photo = request.FILES.get('photo')

#         profile.save() # THIS SAVES TO DATABASE
#         return redirect('matrimony:dashboard')

#     return render(request, 'accounts/edit_profile.html', {'profile': profile})



def edit_profile(request):
    # Get the ID from the session, just like your dashboard does
    pid = request.session.get('profile_id')
    if not pid:
        return redirect('matrimony:login')

    profile = get_object_or_404(Profile, id=pid)

    if request.method == 'POST':
        # 1. Update text fields (Matching your Profile Model names)
        profile.full_name = request.POST.get('full_name')
        profile.bio = request.POST.get('bio')
        profile.religion = request.POST.get('religion')
        profile.caste = request.POST.get('caste')
        profile.education = request.POST.get('education')
        profile.profession = request.POST.get('profession')
        profile.district = request.POST.get('district')
        profile.state = request.POST.get('state')
        
        # 2. Match Model Field: mobile_number
        profile.mobile_number = request.POST.get('mobile')
        
        # 3. Handle Date and Integers safely
        dob = request.POST.get('date_of_birth')
        if dob:
            profile.date_of_birth = dob
            
        height = request.POST.get('height_cm')
        if height and height.isdigit():
            profile.height_cm = int(height)

        # 4. Handle Photo (Only update if a new file is uploaded)
        if request.FILES.get('photo'):
            profile.photo = request.FILES.get('photo')

        # 5. Save and return to dashboard
        profile.save()
        return redirect('accounts:dashboard')

    return render(request, 'accounts/edit_profile.html', {'profile': profile})


def profile_detail(request, pk):
    profile = get_object_or_404(Profile, pk=pk)

    pid = request.session.get('profile_id')
    logged_in_profile = None
    partner_match = {}
    is_interested = False   # ⭐ NEW

    if pid:
        logged_in_profile = Profile.objects.filter(pk=pid).first()

        if logged_in_profile:
            # ⭐ Partner matching logic (UNCHANGED)
            partner_match = {
                "Religion": logged_in_profile.religion == profile.religion,
                "Caste": logged_in_profile.caste == profile.caste,
                "Education": logged_in_profile.education == profile.education,
                "Profession": logged_in_profile.profession == profile.profession,
                "District": logged_in_profile.district == profile.district,
                "State": logged_in_profile.state == profile.state,
                "Gender": logged_in_profile.gender != profile.gender,
            }

            # ⭐ Interest status (NEW)
            is_interested = logged_in_profile.interested_profiles.filter(
                id=profile.id
            ).exists()

    return render(request, 'accounts/profile_detail.html', {
        'profile': profile,
        'logged_in_profile': logged_in_profile,
        'partner_match': partner_match,
        'is_interested': is_interested,   # ⭐ PASS TO TEMPLATE
    })

# 


from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib import messages

import logging


def signup_view(request):
    if request.method == 'POST':
        # 1. Capture Data with debugging prints
        email_val = request.POST.get('email')
        name_val = request.POST.get('name')
        print(f"DEBUG: Attempting signup for {name_val} ({email_val})")

        if User.objects.filter(username=email_val).exists():
            messages.error(request, "Email already exists.")
            return redirect('accounts:signup')

        try:
            # 2. Create User (Triggers signal)
            user = User.objects.create_user(
                username=email_val, 
                email=email_val, 
                password=request.POST.get('dob')
            )

            # 3. Fetch the profile created by signal
            profile = Profile.objects.get(user=user)
            
            # 4. EXPLICITLY set the values (Check these names against your HTML)
            profile.full_name = name_val
            profile.email = email_val
            profile.date_of_birth = request.POST.get('dob')
            profile.religion = request.POST.get('religion', 'Not Specified')
            profile.profession = request.POST.get('profession', 'Not Specified')
            profile.district = request.POST.get('district', 'Not Specified')
            profile.state = request.POST.get('state', 'Not Specified')
            profile.gender = request.POST.get('gender')
            uploaded_photo = request.FILES.get('profile_photo')
            profile.photo = request.POST.get('photo')
            
            # Photo handling
            if request.FILES.get('profile_photo'):
                profile.photo = request.FILES.get('profile_photo')
            
            # 5. Save the data to DB
            profile.save()
            print(f"DEBUG: Profile saved for ID {profile.id}. Religion: {profile.religion}")

            # 6. Crucial: Ensure the session ID is set
            request.session['profile_id'] = profile.id
            
            messages.success(request, "Registration Complete!")
            return redirect('accounts:dashboard')

        except Exception as e:
            print(f"DATABASE ERROR: {e}")
            messages.error(request, f"Entry failed: {e}")
            return render(request, 'accounts/signup.html')

    return render(request, 'accounts/signup.html')





def pricing_view(request):
    return render(request, 'accounts/pricing.html')




# @require_POST
# def mark_interested(request, pk):
#     pid = request.session.get('profile_id')
#     if not pid:
#         return JsonResponse({'success': False, 'message': 'Login required'}, status=401)

#     from_profile = get_object_or_404(Profile, id=pid)
#     to_profile = get_object_or_404(Profile, id=pk)

#     if from_profile != to_profile:
#         from_profile.interested_profiles.add(to_profile)

#     return JsonResponse({'success': True})

from django.shortcuts import render
from django.contrib.admin.views.decorators import staff_member_required
from profiles.models import Profile
from django.contrib.admin.views.decorators import staff_member_required



@require_POST
def mark_interested(request, pk):
    # Get the logged-in user's profile ID from the session
    pid = request.session.get('profile_id')
    
    if not pid:
        return JsonResponse({'success': False, 'message': 'Login required'}, status=401)

    from_profile = get_object_or_404(Profile, id=pid)
    to_profile = get_object_or_404(Profile, id=pk)

    if from_profile == to_profile:
        return JsonResponse({'success': False, 'message': 'Cannot express interest in yourself'}, status=400)

    # Django's .add() automatically prevents duplicates
    from_profile.interested_profiles.add(to_profile)

    return JsonResponse({'success': True})


@staff_member_required
def interest_report(request):
    # Get all users who have marked interest
    profiles = Profile.objects.prefetch_related('interested_profiles').all()
    return render(request, 'accounts/interest_report.html', {'profiles': profiles})






  







def matrimony_notification(request):
    pid = request.session.get('profile_id')
    if not pid:
        return redirect(f"{reverse('matrimony:login')}?next={request.path}")

    profile = get_object_or_404(Profile, id=pid)

    # Get all notifications for this profile
    notifications = MatrimonyNotification.objects.filter(to_profile=profile).order_by('-created_at')

    # Calculate age for from_profile
    for n in notifications:
        if n.from_profile and n.from_profile.date_of_birth:
            today = date.today()
            age = today.year - n.from_profile.date_of_birth.year
            if (today.month, today.day) < (n.from_profile.date_of_birth.month, n.from_profile.date_of_birth.day):
                age -= 1
            n.from_profile.age = age

    # Count unread notifications
    unread_count = notifications.filter(is_read=False).count()

    # Optional: mark all as read when viewing
    notifications.filter(is_read=False).update(is_read=True)

    return render(request, 'accounts/matrimony_notification.html', {
        'profile': profile,
        'notifications': notifications,
        'unread_notifications_count': unread_count,
    })



def upload_documents(request):
    pid = request.session.get('profile_id')
    profile = get_object_or_404(Profile, id=pid)

    if request.method == 'POST':
        if request.FILES.get('id_proof'):
            # 1. Save the document
            profile.id_proof = request.FILES.get('id_proof')
            
            # 2. Automatically enable the blue tick
            profile.is_verified = True 
            profile.save()
            
            # 3. Add success message for the dashboard
            messages.success(request, "Identity Verified Successfully! Your blue tick is now active.")
            
            # 4. Redirect to dashboard
            return redirect('matrimony:dashboard') # Ensure this matches your URL name

    return render(request, 'accounts/upload_documents.html', {'profile': profile})



def chat_list(request):
    user = request.user
    
    # Get messages - if none exist, this will be an empty queryset
    user_messages = Message.objects.filter(Q(sender_id=user.id) | Q(receiver_id=user.id))
    
    chat_user_ids = set()
    for m in user_messages:
        chat_user_ids.add(m.sender_id if m.sender_id != user.id else m.receiver_id)
    
    conversations = [] # Starts empty
    
    # Only runs if there are chat_user_ids
    for uid in chat_user_ids:
        try:
            other_user_profile = Profile.objects.get(user_id=uid)
            last_msg = Message.objects.filter(
                (Q(sender_id=user.id) & Q(receiver_id=uid)) | 
                (Q(sender_id=uid) & Q(receiver_id=user.id))
            ).order_by('-timestamp').first()
            
            conversations.append({
                'other_user': other_user_profile,
                'last_message_text': last_msg.content if last_msg else "No text",
                'last_message_time': last_msg.timestamp if last_msg else None,
            })
        except Profile.DoesNotExist:
            continue

    # Sorting conversations so latest message is on top
    conversations.sort(key=lambda x: x['last_message_time'] or datetime.datetime.min, reverse=True)

    return render(request, 'accounts/chat_list.html', {
        'conversations': conversations,  # If this is [], the template shows "No messages found"
        'active_chat_user': None,
        'messages': [],
        'profile': getattr(user, 'profile', None),
    })

def send_message(request, profile_id):
    if request.method == "POST":
        receiver_profile = get_object_or_404(Profile, id=profile_id)
        content = request.POST.get('message')
        
        if content:
            Message.objects.create(
                sender=request.user,
                receiver=receiver_profile.user,
                content=content
            )
        return redirect(f'/chat/?chat_with={profile_id}')
    return redirect('accounts:chat_list')



def chat_view(request, partner_id):
    # 1. Security: If not logged in, go to login page
    if not request.user.is_authenticated:
        # Using the full path ensures no 404
        return redirect('/accounts/login/') 

    sender = request.user 
    receiver = get_object_or_404(User, id=partner_id)

    # 2. Saving Logic: When user hits 'Send'
    if request.method == 'POST':
        content = request.POST.get('content', '').strip()
        if content:
            # This line saves directly to your 'user_messages' table
            Message.objects.create(
                sender=sender,
                receiver=receiver,
                content=content
            )
        # Redirect back to the same chat page to see the new message
        return redirect('matrimony:chat_view', partner_id=partner_id)

    # 3. Load History: Get all old messages to show in the HTML
    messages = Message.objects.filter(
        sender__in=[sender, receiver],
        receiver__in=[sender, receiver]
    ).order_by('timestamp')

    return render(request, 'chat/chat_view.html', {
        'partner': receiver,
        'messages': messages
    })