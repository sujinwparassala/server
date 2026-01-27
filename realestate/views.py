from django.shortcuts import render,redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import login, authenticate,logout
from .models import Property
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Property, RealEstateProfile
from .forms import RealEstateProfileForm
from django.db.models import F,Q
from django.core.cache import cache
from django.core.paginator import Paginator
from django.utils import timezone
from datetime import timedelta
from rest_framework_simplejwt.tokens import RefreshToken # If using JWT
from .otp_utils import create_otp, verify_otp
from .models import OTP





# Create your views here.


from .models import Property  # import your model






# def place(request):
#     # 1. Get the filtered properties
#     property_list = (
#         Property.objects.using('realestate')
#         .filter(Q(status__iexact='available') | Q(status__iexact='active'))
#         .order_by('-id')
#     )
    
#     # 2. Set up Paginator (Show 6 properties per page)
#     paginator = Paginator(property_list, 6) 
    
#     # 3. Get the current page number from the URL (e.g., ?page=2)
#     page_number = request.GET.get('page')
#     properties = paginator.get_page(page_number)

#     return render(request, 'realestate/realestate-home.html', {
#         'properties': properties
#     })

def place(request):
    # Fetch properties
    property_list = Property.objects.using('realestate').filter(
        Q(status__iexact='available') | Q(status__iexact='active')
    ).order_by('-id')
    
    # Total Count for the Header
    total_count = property_list.count()
    
    # Set to 10 per page
    paginator = Paginator(property_list, 10) 
    page_number = request.GET.get('page')
    properties = paginator.get_page(page_number)

    return render(request, 'realestate/realestate-home.html', {
        'properties': properties,
        'total_count': total_count
    })



def detail(request, id):
    property = get_object_or_404(Property, id=id)
    return render(request, 'realestate/property-detail.html', {'property': property})


#@login_required (login_url='/real-estate/signin/')
def signin(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        # Authenticate against the realestate DB
        user = authenticate(username=email, password=password)

        if user is not None:
            # Login the user
            login(request, user)
            #messages.success(request, f"Welcome back, {user.first_name}!")
            return redirect('dashboard')  # Redirect to dashboard view
        else:
            messages.error(request, "Invalid email or password. Please try again.")
            return render(request, 'realestate/realestate-signin.html', {
                'email': email
            })

    # GET request
    return render(request, 'realestate/realestate-signin.html')

def signup(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        password = request.POST.get('password')

        if User.objects.filter(username=email).exists():
            messages.error(request, "Email already registered.")
            return render(request, 'realestate/realestate-signup.html', {'name': name, 'email': email})

        try:
            # 1️⃣ Create user in default DB (auth system)
            user = User.objects.create_user(username=email, email=email, password=password, first_name=name)

            # 2️⃣ Optionally create Property in realestate DB
            # new_property = Property(
            #     title=request.POST.get('title'),
            #     owner_name=name,
            #     owner_email=email,
            #     ...
            # )
            # new_property.save(using='realestate')

            # 3️⃣ Authenticate and login
            user = authenticate(request, username=email, password=password)
            if user:
                login(request, user)
                messages.success(request, f"Welcome {name}, account created successfully!")
                return redirect('dashboard')

        except Exception as e:
            messages.error(request, f"Signup failed: {e}")
            return render(request, 'realestate/realestate-signup.html', {'name': name, 'email': email})

    return render(request, 'realestate/realestate-signup.html')


# def dashboard(request):
#     user_email = request.user.email

#     # 1. Fetch properties from the 'realestate' database
#     properties = Property.objects.using('realestate')\
#         .filter(owner_email=user_email)\
#         .order_by('-id')
#     all_clicks = request.session.get('global_property_clicks', {})
#     # 2. Define Chart Labels and Data (Fixes NameError)
#     # We use a list comprehension to get titles and click counts
#     chart_labels = []
#     chart_data = []
#     for p in properties:
#         chart_labels.append(p.title)
#         # Look for the ID in our session dictionary; if not found, count is 0
#         count = all_clicks.get(str(p.id), 0)
#         chart_data.append(count)

#     # 3. Fetch Profile
#     profile = RealEstateProfile.objects.using('realestate')\
#         .filter(user=request.user)\
#         .first()
    
#     completion = profile.profile_completion() if profile else 0
#     has_sold_property = properties.filter(status='sold').exists()

#     context = {
#         'properties': properties,
#         'profile': profile,
#         'completion': completion,
#         'has_sold_property': has_sold_property,
#         'chart_labels': chart_labels,
#         'chart_data': chart_data,
#     }

#     return render(request, 'realestate/realestate-dashboard.html', context)






@login_required(login_url='otp_request')
def dashboard(request):
    profile = RealEstateProfile.objects.using('realestate')\
        .filter(user=request.user)\
        .first()

    completion = profile.profile_completion() if profile else 0

    user_email = request.user.email
    all_listing_query = Property.objects.using('realestate')\
        .filter(owner_email=user_email)\
        .order_by('-id')

    paginator = Paginator(all_listing_query, 12)
    page_number = request.GET.get('page', 1)
    paged_listings = paginator.get_page(page_number)

    context = {
        'properties': paged_listings,
        'profile': profile,
        'completion': completion,
        'total_count': all_listing_query.count(),
        'sold_count': all_listing_query.filter(status='sold').count(),
    }

    return render(request, 'realestate/realestate-dashboard.html', context)

# @login_required
def add_property(request):
    if request.method == 'POST':
        try:
            # 1. Capture Data from Form
            title = request.POST.get('title')
            price = request.POST.get('price')
            location = request.POST.get('location')
            lat = request.POST.get('latitude')
            lng = request.POST.get('longitude')
            
            # 2. Attempt to Create in realestate_db
            Property.objects.using('realestate').create(
                title=title,
                price=price if price else 0,
                location=location,
            
                property_type=request.POST.get('property_type'),
                transaction_type=request.POST.get('transaction_type'),
                owner_email=request.user.email,
                owner_name=request.user.username,
                image=request.FILES.get('image'),
                status="Active"
            )
            
            # SUCCESS MESSAGE
            messages.success(request, f"Property '{title}' added successfully!")
            messages.success(request, "Profile updated successfully", extra_tags='matrimony')

            return redirect('dashboard')

        except Exception as e:
            # FAILURE MESSAGE
            # This catches DB errors (like missing tables or invalid data)
            messages.error(request, f"Database Error: Could not add property. {str(e)}")
            return render(request, 'realestate/realestate-add_property.html')

    return render(request, 'realestate/realestate-add_property.html')


from django.shortcuts import get_object_or_404

#@login_required
def edit_property(request, id):
    property = get_object_or_404(Property, id=id)
    
    if request.method == 'POST':
        property.title = request.POST.get('title')
        property.property_type = request.POST.get('property_type')
        property.transaction_type = request.POST.get('transaction_type')
        property.price = request.POST.get('price')
        property.location = request.POST.get('location')
        property.address = request.POST.get('address')
        property.bedrooms = request.POST.get('bedrooms')
        property.bathrooms = request.POST.get('bathrooms')
        property.area_sqft = request.POST.get('area_sqft')
        property.furnished = request.POST.get('furnished') == 'on'
        property.owner_name = request.POST.get('owner_name')
        property.owner_phone = request.POST.get('owner_phone')
        property.owner_email = request.POST.get('owner_email')
        if request.FILES.get('image'):
            property.image = request.FILES.get('image')
        property.status = request.POST.get('status')
        property.save()
        return redirect('dashboard')
    
    return render(request, 'realestate/realestate-edit_property.html', {'property': property})

def realestate_logout(request):
    logout(request)
    return redirect('realestate_home')


def realestate_profile(request):
    # get the profile using user_id
    profile, created = RealEstateProfile.objects.using('realestate').get_or_create(
        user_id=request.user.id,
        defaults={
            'name': request.user.get_full_name() or request.user.username,
            'email': request.user.email
        }
    )

    if request.method == "POST":
        form = RealEstateProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            # Save form without committing to DB
            profile_instance = form.save(commit=False)
            profile_instance.is_completed = True
            # Save to the correct database
            profile_instance.save(using='realestate')
            form.save_m2m()
            messages.success(request, "Profile updated successfully!")
            return redirect("realestate_profile")
    else:
        form = RealEstateProfileForm(instance=profile)

    return render(
        request,
        "realestate/realestate_profile.html",
        {"form": form, "profile": profile}
    )

def contact(request):
    
    return render(request, 'realestate/realestate_contact.html',)




def property_detail(request, pk):
    # 1. Create a unique key for this property
    cache_key = f'property_views_{pk}'
    
    # 2. Increase the count by 1 (default to 0 if it doesn't exist)
    new_count = cache.get(cache_key, 0) + 1
    cache.set(cache_key, new_count, timeout=None) # None means it lasts until server restart
    
    # ... rest of your detail view logic ...
    return render(request, 'realestate/property_detail.html', {'pk': pk})



def toggle_property_status(request, id):
    # Fetch from realestate database
    property = get_object_or_404(Property.objects.using('realestate'), id=id)
    
    # Simple Toggle Logic
    if property.status.lower() == 'sold':
        property.status = 'active'
    else:
        property.status = 'sold'
        
    property.save(using='realestate')
    return redirect('dashboard')


def building_plan(request):
    return render(request, 'realestate/realestate-building-plan.html')



# OTP request
def otp_request(request):
    if request.method == "POST":
        phone = request.POST.get('phone')
        email = request.POST.get('email')
        
        # 1. Check if the user exists in the RealEstateProfile table
        from .models import RealEstateProfile
        
        # We query the 'realestate' database specifically
        user_exists = RealEstateProfile.objects.using('realestate').filter(
            Q(phone=phone) | Q(email=email)
        ).exists()

        if not user_exists:
            messages.error(request, "This number/email is not registered in our system.")
            return render(request, 'realestate/otp_request.html')

        # 2. If exists, proceed with OTP
        identifier = phone if phone else email
        
        # Find the Auth User to link the OTP (Optional but helpful)
        user = User.objects.filter(Q(username=phone) | Q(email=email)).first()

        #create_otp(phone=phone, email=email, user=user)
        create_otp(email=identifier)
        messages.success(request, f"OTP sent to {identifier}")
        
        return redirect('otp_verify', identifier=identifier)

    return render(request, 'realestate/otp_request.html')

    


# OTP verify
def otp_verify(request, identifier):
    if request.method == "POST":
        otp_code = request.POST.get('otp')
        is_email = "@" in identifier
        
        # 1. Verify OTP
        success = verify_otp(email=identifier if is_email else None, 
                            phone=None if is_email else identifier, 
                            otp_code=otp_code)

        if success:
            # 2. THE LOGIC FIX: Search for the user in multiple ways
            # Sometimes the user is saved as '9876543210', sometimes '+919876543210'
            if is_email:
                user = User.objects.filter(email=identifier).first()
            else:
                # Search username OR a custom phone field if you have one
                user = User.objects.filter(Q(username=identifier) | Q(username__contains=identifier)).first()

            if user:
                # 3. LOG THEM IN
                login(request, user)
                messages.success(request, "Welcome back!")
                return redirect('dashboard')
            else:
                # 4. LOGIC FAIL FALLBACK: 
                # If they verified OTP but we can't find them, they are a new user.
                messages.error(request, "OTP Verified, but no account found with this number.")
                return redirect('otp_request')
        else:
            messages.error(request, "Invalid OTP code.")

    return render(request, 'realestate/otp_verify.html', {'identifier': identifier})