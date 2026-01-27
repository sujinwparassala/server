from django.db import models
from django.contrib.auth.models import User

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    email = models.EmailField(null=True, blank=True)
    full_name = models.CharField(max_length=100)
    date_of_birth = models.DateField()
    gender = models.CharField(max_length=20)
    height_cm = models.IntegerField(null=True, blank=True)
    
    # Personal Info
    religion = models.CharField(max_length=100, blank=True, null=True)
    caste = models.CharField(max_length=100, blank=True, null=True)
    education = models.CharField(max_length=200, blank=True, null=True)
    profession = models.CharField(max_length=200, blank=True, null=True)
    bio = models.TextField(blank=True, null=True)
    interests = models.CharField(max_length=255, blank=True, null=True)
    habits = models.CharField(max_length=255, blank=True, null=True)

    # Location
    country = models.CharField(max_length=100, default="India")
    state = models.CharField(max_length=100, blank=True, null=True)
    district = models.CharField(max_length=100, blank=True, null=True)

    # Preferences (The fields causing the crash)
    pref_age_min = models.IntegerField(null=True, blank=True)
    pref_age_max = models.IntegerField(null=True, blank=True)
    pref_religion = models.CharField(max_length=100, blank=True, null=True)
    pref_district = models.CharField(max_length=100, blank=True, null=True)
    
    photo = models.ImageField(upload_to='profiles/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    interested_profiles = models.ManyToManyField('self', symmetrical=False, related_name='interested_by', blank=True)

    # def __str__(self):
    #     return self.full_name

    # def __str__(self):
    #     return self.full_name

    def __str__(self):
        return f"{self.full_name} ({self.email})"

