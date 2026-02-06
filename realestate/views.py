from django.shortcuts import render,redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import login, authenticate,logout
from .models import Property
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Property, RealEstateProfile
from .forms import RealEstateProfileForm
from django.db.models import F,Q,Sum
from django.core.cache import cache
from django.core.paginator import Paginator
from django.utils import timezone
from datetime import timedelta
from rest_framework_simplejwt.tokens import RefreshToken # If using JWT
from .otp_utils import create_otp, verify_otp
from .models import OTP






def place(request):
    # Fetch properties
    property_list = Property.objects.using('realestate').filter(
        Q(status__iexact='available') | Q(status__iexact='active')
    ).order_by('-id')
    
    # Total Count for the Header
    total_count = property_list.count()
    
    # Set to 10 per page
    paginator = Paginator(property_list, 12) 
    page_number = request.GET.get('page')
    properties = paginator.get_page(page_number)

    return render(request, 'realestate/realestate-home.html', {
        'properties': properties,
        'total_count': total_count
    })



def detail(request, id):
    # 1. Fetch data safely
    property_obj = get_object_or_404(Property.objects.using('realestate'), id=id)
    
    # 2. Re-enable the Smart Counter (Professional Touch)
    session_key = f'viewed_property_{id}'
    if not request.session.get(session_key, False):
        property_obj.views_count += 1
        property_obj.save(using='realestate')
        request.session[session_key] = True 
    
    # 3. Render (Using 'property' as the key to match your HTML)
    return render(request, 'realestate/property-detail.html', {'property': property_obj})

#@login_required (login_url='/real-estate/signin/')
def signin(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        user = authenticate(username=email, password=password)

        if user is not None:
            login(request, user)
            # SUCCESS: This will be delivered to the Dashboard
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect('realestate:dashboard')
        else:
            # ERROR: This will stay on the Sign-in page
            messages.error(request, "Invalid email or password. Please try again.")
            return render(request, 'realestate/realestate-signin.html', {'email': email})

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
                return redirect('realestate:dashboard')

        except Exception as e:
            messages.error(request, f"Signup failed: {e}")
            return render(request, 'realestate/realestate-signup.html', {'name': name, 'email': email})

    return render(request, 'realestate/realestate-signup.html')









#@login_required(login_url='otp_request')

# def dashboard(request):
#     # 1. Safety Check
#     if not request.user.is_authenticated:
#         messages.error(request, "Please sign in to access your dashboard.")
#         return redirect('realestate:signin')

#     user_email = request.user.email  # SAFE now

#     # 2. Fetch Profile & Completion
#     profile = RealEstateProfile.objects.using('realestate').filter(
#         user_id=request.user.id
#     ).first()
#     completion = profile.profile_completion() if profile else 0

#     # ---------------------------------------------------
#     # LEFT SIDE → USER OWNED LISTINGS (My Listings)
#     # ---------------------------------------------------
#     my_listings_qs = Property.objects.using('realestate').filter(
#         owner_email=user_email
#     ).order_by('-id')

#     total_views = my_listings_qs.aggregate(
#         Sum('views_count')
#     )['views_count__sum'] or 0

#     featured_count = my_listings_qs.filter(
#         is_featured=True
#     ).count()

#     active_count = my_listings_qs.filter(
#         status__iexact='available'
#     ).count()

#     sold_count = my_listings_qs.filter(
#         status__iexact='sold'
#     ).count()

#     my_paginator = Paginator(my_listings_qs, 6)
#     my_page_number = request.GET.get('my_page')
#     my_properties = my_paginator.get_page(my_page_number)

#     # ---------------------------------------------------
#     # RIGHT SIDE → ALL LISTINGS (Full Database)
#     # ---------------------------------------------------
#     all_listings_qs = Property.objects.using('realestate').filter(
#         Q(status__iexact='available') | Q(status__iexact='active')
#     ).order_by('-id')

#     all_paginator = Paginator(all_listings_qs, 10)
#     all_page_number = request.GET.get('page')
#     all_properties = all_paginator.get_page(all_page_number)

#     # ---------------------------------------------------
#     # CONTEXT
#     # ---------------------------------------------------
#     context = {
#         # Profile
#         'profile': profile,
#         'completion': completion,

#         # Left side (My listings)
#         'my_properties': my_properties,
#         'my_total_count': my_listings_qs.count(),
#         'total_views': total_views,
#         'featured_count': featured_count,
#         'active_count': active_count,
#         'sold_count': sold_count,

#         # Right side (All listings)
#         'properties': all_properties,
#         'total_count': all_listings_qs.count(),
#     }

#     return render(request, 'realestate/realestate-dashboard.html', context)




def dashboard(request):
    # 1. Safety Check
    if not request.user.is_authenticated:
        messages.error(request, "Please sign in to access your dashboard.")
        return redirect('realestate:signin')

    user_email = request.user.email 

    # 2. Fetch Profile & Completion
    properties = Property.objects.all().order_by('-likes')
    profile = RealEstateProfile.objects.using('realestate').filter(
        user_id=request.user.id
    ).first()
    completion = profile.profile_completion() if profile else 0

    # ---------------------------------------------------
    # LEFT SIDE → USER OWNED LISTINGS (My Listings)
    # ---------------------------------------------------
    my_listings_qs = Property.objects.using('realestate').filter(
        owner_email=user_email
    ).order_by('-id')

    total_views = my_listings_qs.aggregate(Sum('views_count'))['views_count__sum'] or 0
    active_count = my_listings_qs.filter(status__iexact='available').count()
    sold_count = my_listings_qs.filter(status__iexact='sold').count()
    featured_count = my_listings_qs.filter(is_featured=True).count()

    my_paginator = Paginator(my_listings_qs, 8)
    my_page_number = request.GET.get('my_page')
    my_properties = my_paginator.get_page(my_page_number)

    # ---------------------------------------------------
    # RIGHT SIDE → ALL LISTINGS (With Filtering)
    # ---------------------------------------------------
    all_listings_qs = Property.objects.using('realestate').filter(
        Q(status__iexact='available') | Q(status__iexact='active')
    ).order_by('-id')

    # --- GET FILTER PARAMETERS ---
    search_query = request.GET.get('q')
    loc_query = request.GET.get('location')
    prop_type = request.GET.get('type')
    price_range = request.GET.get('price')

    # --- APPLY FILTERS ---
    if search_query:
        all_listings_qs = all_listings_qs.filter(title__icontains=search_query)
    
    if loc_query:
        all_listings_qs = all_listings_qs.filter(location__icontains=loc_query)

    if prop_type:
        all_listings_qs = all_listings_qs.filter(property_type__iexact=prop_type)

    if price_range:
        if price_range == '0-50':
            all_listings_qs = all_listings_qs.filter(price__lt=5000000)
        elif price_range == '50-100':
            all_listings_qs = all_listings_qs.filter(price__gte=5000000, price__lte=10000000)
        elif price_range == '100+':
            all_listings_qs = all_listings_qs.filter(price__gt=10000000)

    # --- PAGINATION FOR ALL LISTINGS ---
    all_paginator = Paginator(all_listings_qs, 9)
    all_page_number = request.GET.get('page')
    all_properties = all_paginator.get_page(all_page_number)

    # ---------------------------------------------------
    # CONTEXT
    # ---------------------------------------------------
    context = {
        'profile': profile,
        'completion': completion,
        'my_properties': my_properties,
        'my_total_count': my_listings_qs.count(),
        'total_views': total_views,
        'featured_count': featured_count,
        'active_count': active_count,
        'sold_count': sold_count,

        # Right side
        'properties': all_properties,
        'total_count': all_listings_qs.count(),
       
        
        # Keep filters in the input boxes after refresh
        'filters': request.GET 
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
                image2=request.FILES.get('image2'),
                image3=request.FILES.get('image3'),
                image4=request.FILES.get('image4'),
                image5=request.FILES.get('image5'),
                status="Active"
            )
            
            # SUCCESS MESSAGE
            messages.success(request, f"Property '{title}' added successfully!")
            messages.success(request, "Profile updated successfully", extra_tags='matrimony')

            return redirect('realestate:dashboard')

        except Exception as e:
            # FAILURE MESSAGE
            # This catches DB errors (like missing tables or invalid data)
            messages.error(request, f"Database Error: Could not add property. {str(e)}")
            return render(request, 'realestate/realestate-add_property.html')

    return render(request, 'realestate/realestate-add_property.html')


from django.shortcuts import get_object_or_404

#@login_required
def edit_property(request, id):
    # 1. Fetch the EXACT existing property
    # Using 'using' only if you have a multi-database setup
    property_obj = get_object_or_404(Property.objects.using('realestate'), id=id)

    if request.method == 'POST':
        # 2. Update existing fields (Don't create a new object!)
        property_obj.title = request.POST.get('title')
        
        # CRITICAL: If these fields are missing in HTML, they save as NULL
        # We provide the current value as a fallback
        property_obj.property_type = request.POST.get('property_type', property_obj.property_type)
        property_obj.transaction_type = request.POST.get('transaction_type', property_obj.transaction_type)
        
        property_obj.price = request.POST.get('price')
        property_obj.old_price = request.POST.get('old_price') or 0
        property_obj.location = request.POST.get('location')
        property_obj.address = request.POST.get('address')
        property_obj.bedrooms = request.POST.get('bedrooms') or 0
        property_obj.bathrooms = request.POST.get('bathrooms') or 0
        property_obj.area_sqft = request.POST.get('area_sqft') or 0
        property_obj.status = request.POST.get('status', property_obj.status)
        
        # Handle Checkbox
        property_obj.furnished = 'furnished' in request.POST

        # 3. Handle Images safely
        # We only update the image if a NEW file was actually uploaded
        if 'image' in request.FILES:
            property_obj.image = request.FILES['image']
        if 'image2' in request.FILES:
            property_obj.image2 = request.FILES['image2']
        if 'image3' in request.FILES:
            property_obj.image3 = request.FILES['image3']
        if 'image4' in request.FILES:
            property_obj.image4 = request.FILES['image4']

        # 4. Save specifically to the 'realestate' database
        property_obj.save(using='realestate')
        
        return redirect('realestate:dashboard')

    return render(request, 'realestate/realestate-edit_property.html', {'property': property_obj})
    
    

def realestate_logout(request):
    logout(request)
    return redirect('realestate:realestate_home')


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
            return redirect("realestate:realestate_profile")
    else:
        form = RealEstateProfileForm(instance=profile)

    return render(
        request,
        "realestate/realestate_profile.html",
        {"form": form, "profile": profile}
    )

def contact(request):
    
    return render(request, 'realestate/realestate_contact.html',)




# def property_detail(request, pk):
#     property_obj = get_object_or_404(Property.objects.using('realestate'), pk=pk)
    
#     # Session-based view counting
#     session_key = f'viewed_property_{pk}'
#     if not request.session.get(session_key, False):
#         property_obj.views_count += 1
#         property_obj.save(using='realestate')
#         request.session[session_key] = True 
        
#     # FIX: Point to your EXACT filename on D: drive
#     #return render(request, 'realestate/realestate-property_detail.html', {'property': property_obj})
#     return render(request, 'realestate/property-detail.html', {'property': property_obj})



def toggle_property_status(request, id):
    # Fetch from realestate database
    property = get_object_or_404(Property.objects.using('realestate'), id=id)
    
    # Simple Toggle Logic
    if property.status.lower() == 'sold':
        property.status = 'active'
    else:
        property.status = 'sold'
        
    property.save(using='realestate')
    return redirect('realestate:dashboard')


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
        
        return redirect('realestate:otp_verify', identifier=identifier)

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
                return redirect('realestate:dashboard')
            else:
                # 4. LOGIC FAIL FALLBACK: 
                # If they verified OTP but we can't find them, they are a new user.
                messages.error(request, "OTP Verified, but no account found with this number.")
                return redirect('realestate:otp_request')
        else:
            messages.error(request, "Invalid OTP code.")

    return render(request, 'realestate/otp_verify.html', {'identifier': identifier})


def property_detail(request, pk):
    # Fetch from the 'realestate' database
    property_obj = get_object_or_404(Property.objects.using('realestate'), pk=pk)
    
    # 1. Increment the view count directly in the database
    # Using F() prevents data loss if two people click at the same time
    Property.objects.using('realestate').filter(pk=pk).update(views_count=F('views_count') + 1)
    
    # 2. Refresh the object to show the updated count in the template if needed
    property_obj.refresh_from_db(using='realestate')
    
    return render(request, 'realestate/property_detail.html', {'property': property_obj})




def property_report(request):
    # Get all properties for the logged-in user
    user_properties = Property.objects.using('realestate').filter(owner_email=request.user.email)
    
    # Calculate Analytics
    total_listings = user_properties.count()
    total_views = user_properties.aggregate(Sum('views_count'))['views_count__sum'] or 0
    sold_properties = user_properties.filter(status__iexact='sold').count()
    active_properties = total_listings - sold_properties
    
    context = {
        'properties': user_properties,
        'total_listings': total_listings,
        'total_views': total_views,
        'sold_count': sold_properties,
        'active_count': active_properties,
    }
    return render(request, 'realestate/property-report.html', context)





from .models import RealEstateInquiry


def contact_view(request):
    if request.method == "POST":
        name = request.POST.get('name')
        email = request.POST.get('email')
        mobile = request.POST.get('mobile_number')
        subject = request.POST.get('subject')
        message = request.POST.get('message')

        if not all([name, email, mobile, subject, message]):
            messages.error(request, "All fields are required.")
            return redirect('realestate:contact')

        RealEstateInquiry.objects.using('realestate').create(
            user_id=request.user.id if request.user.is_authenticated else None,
            name=name,
            email=email,
            mobile_number=mobile,
            subject=subject,
            message=message
        )

        messages.success(request, "Thank you! We will contact you soon.")
        return redirect('realestate:contact')

    return render(request, 'realestate/realestate_contact.html')


from django.db.models import F
from .models import Property

def handle_vote(request, property_id, vote_type):
    property = Property.objects.get(id=property_id)
    if vote_type == 'up':
        property.likes = F('likes') + 1
    elif vote_type == 'down':
        property.dislikes = F('dislikes') + 1
    property.save()
    # Redirect back to the page


from django.shortcuts import get_object_or_404, redirect
from .models import Property
from django.db.models import F

def property_vote(request, pk, vote_type):
    property_item = get_object_or_404(Property, pk=pk)
    if vote_type == 'up':
        property_item.likes = F('likes') + 1
    elif vote_type == 'down':
        property_item.dislikes = F('dislikes') + 1
    property_item.save()
    
    # This takes the user back to the detail page after voting
    return redirect('realestate:property_detail', pk=pk)

def property_vote(request, pk, vote_type):
    property_item = get_object_or_404(Property, pk=pk)
    
    # ... your likes/dislikes logic ...
    property_item.save()

    # CHANGE pk=pk TO id=pk 
    return redirect('realestate:property_detail', id=pk)