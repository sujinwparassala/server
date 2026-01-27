from django.db import models
from django.contrib.auth.models import User
# models.py
from django.utils import timezone
from datetime import timedelta


class RealEstateProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=15, null=True, blank=True)
    city = models.CharField(max_length=100, null=True, blank=True)
    address = models.TextField(null=True, blank=True)
    occupation = models.CharField(max_length=100, null=True, blank=True)
    budget = models.BigIntegerField(null=True, blank=True)
    is_completed = models.BooleanField(default=False)
    profile_image = models.ImageField(upload_to="realestate/profile/", null=True, blank=True)

    def __str__(self):
        return self.email

    # def profile_completion(self):
    #     fields = [
    #         self.phone,
    #         self.city,
    #         self.address,
    #         self.occupation,
    #         self.budget,
    #     ]
    #     filled = sum(1 for f in fields if f)
    #     total = len(fields)
    #     return int((filled / total) * 100) if total > 0 else 0
    def profile_completion(self):
        fields = [
            self.phone, self.city, self.address, 
            self.occupation, self.budget, self.profile_image # Added image here
        ]
        filled = sum(1 for f in fields if f)
        total = len(fields)
        return int((filled / total) * 100) if total > 0 else 0


class Property(models.Model):
    PROPERTY_TYPES = [
        ('apartment', 'Apartment'),
        ('villa', 'Villa'),
        ('plot', 'Plot'),
        ('house', 'Independent House'),
    ]

    TRANSACTION_TYPES = [
        ('sell', 'Sell'),
        ('rent', 'Rent'),
    ]

    STATUS_CHOICES = [
        ('available', 'Available'),
        ('sold', 'Sold'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField(null=True, blank=True)
    property_type = models.CharField(max_length=20, choices=PROPERTY_TYPES)
    transaction_type = models.CharField(max_length=10, choices=TRANSACTION_TYPES)
    price = models.BigIntegerField(null=True, blank=True)
    location = models.CharField(max_length=150, null=True, blank=True)
    address = models.TextField(null=True, blank=True)
    bedrooms = models.PositiveSmallIntegerField(null=True, blank=True)
    bathrooms = models.PositiveSmallIntegerField(null=True, blank=True)
    area_sqft = models.IntegerField(null=True, blank=True)
    furnished = models.BooleanField(default=False)
    owner_name = models.CharField(max_length=100, null=True, blank=True)
    owner_phone = models.CharField(max_length=15, null=True, blank=True)
    owner_email = models.EmailField(null=True, blank=True)
    image = models.ImageField(upload_to='properties/', null=True, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='available')
    created_at = models.DateTimeField(auto_now_add=True)
    click_count = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.title







class OTP(models.Model):
    user_id = models.IntegerField(null=True, blank=True)  # optional: store auth user ID
    phone = models.CharField(max_length=15, null=True, blank=True)
    email = models.EmailField(null=True, blank=True)
    otp = models.CharField(max_length=6)
    purpose = models.CharField(max_length=20, default='login')
    app_name = models.CharField(max_length=50, default='realestate')  # optional to distinguish apps
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'common_otp'  # THIS tells Django to use the manually created table

    def __str__(self):
        return f"{self.email or self.phone} - {self.otp}"
