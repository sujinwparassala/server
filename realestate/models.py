from django.db import models
from django.contrib.auth.models import User
# models.py
from django.utils import timezone
from datetime import timedelta


class RealEstateProfile(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True,db_constraint=False)
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=15, null=True, blank=True)
    city = models.CharField(max_length=100, null=True, blank=True)
    address = models.TextField(null=True, blank=True)
    occupation = models.CharField(max_length=100, null=True, blank=True)
    budget = models.BigIntegerField(null=True, blank=True)
    is_completed = models.BooleanField(default=False)
    profile_image = models.ImageField(upload_to="realestate/profile/", null=True, blank=True)
    contact_subject = models.CharField(max_length=200, null=True, blank=True)
    contact_message = models.TextField(null=True, blank=True)
    message_date = models.DateTimeField(auto_now=True)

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
    transaction_type = models.CharField(max_length=10, choices=TRANSACTION_TYPES,default='sell')
    price = models.BigIntegerField(null=True, blank=True)
    old_price = models.BigIntegerField(null=True, blank=True)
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
    image2 = models.ImageField(upload_to='properties/', null=True, blank=True)
    image3 = models.ImageField(upload_to='properties/', null=True, blank=True)
    image4 = models.ImageField(upload_to='properties/', null=True, blank=True)
    image5 = models.ImageField(upload_to='properties/', null=True, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='available')
    created_at = models.DateTimeField(auto_now_add=True)
    click_count = models.PositiveIntegerField(default=0,null=True, blank=True)
    views_count = models.PositiveIntegerField(default=0,)
    likes = models.PositiveIntegerField(default=0,null=True, blank=True)
    dislikes = models.PositiveIntegerField(default=0,)
    is_featured = models.BooleanField(default=False,null=True, blank=True)

    def __str__(self):
        return self.title
    def save(self, *args, **kwargs):
        if self.pk:
            original = Property.objects.get(pk=self.pk)
            # If the price has changed, save the old price
            if original.price != self.price:
                self.old_price = original.price
        super().save(*args, **kwargs)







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



class RealEstateInquiry(models.Model):
    user_id = models.IntegerField(null=True, blank=True)
    name = models.CharField(max_length=100, null=True, blank=True)
    email = models.EmailField(max_length=254, null=True, blank=True)
    mobile_number = models.CharField(max_length=15, null=True, blank=True)
    subject = models.CharField(max_length=200)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'realestate_inquiry'
        managed = False







