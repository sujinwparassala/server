# import random
# from django.utils import timezone
# import requests
# import random
# from django.conf import settings
# from datetime import timedelta

# def send_sms_via_gateway(phone, code):
#     """Example for an SMS Gateway (like Twilio, Infobip, or MSG91)"""
#     # url = f"https://api.gateway.com/send?to={phone}&message=Your code is {code}"
#     # requests.get(url)
#     print(f"REAL WORLD: Sending SMS to {phone} with code {code}") # Replace with API call

# def create_otp(phone=None, email=None, user=None, purpose='login'):
#     from .models import OTP
#     code = str(random.randint(1000, 9999))
    
#     otp_entry = OTP.objects.create(
#         phone=phone,
#         email=email,
#         user_id=user.id if user else None,
#         otp=code,
#         purpose=purpose
#     )
    
#     # LIVE LOGIC: Send the code to the user's device
#     if phone:
#         send_sms_via_gateway(phone, code)
#     elif email:
#         # Use Django's send_mail function
#         from django.core.mail import send_mail
#         send_mail('Your Login OTP', f'Code: {code}', 'noreply@realestate.com', [email])
        
#     return otp_entry

# def verify_otp(phone=None, email=None, otp_code=None):
#     from .models import OTP
#     # Look for OTP created in the last 10 minutes
#     time_limit = timezone.now() - timedelta(minutes=10)
    
#     otp_entry = OTP.objects.filter(
#         phone=phone,
#         email=email,
#         otp=otp_code,
#         is_verified=False,
#         created_at__gte=time_limit # Security: Check expiry
#     ).last()

#     if otp_entry:
#         otp_entry.is_verified = True
#         otp_entry.save()
#         return True
#     return False
   

import random
from django.core.mail import send_mail
from django.conf import settings
from .models import OTP
from datetime import timedelta
from django.utils import timezone



def create_otp(email=None, phone=None, user_id=None, purpose='login'):
    import random
    from .models import OTP
    from django.core.mail import send_mail
    from django.conf import settings

    code = str(random.randint(1000, 9999))

    OTP.objects.create(
        email=email,
        phone=phone,
        user_id=user_id,
        otp=code,
        purpose=purpose
    )

    print("SENDING OTP TO:", email)

    if email:
        send_mail(
            subject="CityVilla OTP Verification",
            message=f"Your OTP is {code}",
            from_email=settings.EMAIL_HOST_USER,
            recipient_list=[email],
            fail_silently=False
        )

    return code

def verify_otp(phone=None, email=None, otp_code=None):
    # Move import inside
    from .models import OTP 
    
    time_limit = timezone.now() - timedelta(minutes=10)
    
    try:
        otp_entry = OTP.objects.get(
            phone=phone,
            email=email,
            otp=otp_code,
            is_verified=False,
            created_at__gte=time_limit
        )
        otp_entry.is_verified = True
        otp_entry.save()
        return True
    except OTP.DoesNotExist:
        return False