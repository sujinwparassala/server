from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone
import datetime

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    email = models.EmailField(null=True, blank=True)
    mobile_number = models.CharField(max_length=15, null=True, blank=True)
    full_name = models.CharField(max_length=100,blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=20,blank=True)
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

    # Preferences
    pref_age_min = models.IntegerField(null=True, blank=True)
    pref_age_max = models.IntegerField(null=True, blank=True)
    pref_religion = models.CharField(max_length=100, blank=True, null=True)
    pref_district = models.CharField(max_length=100, blank=True, null=True)
    
    photo = models.ImageField(upload_to='profiles/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    interested_profiles = models.ManyToManyField('self', symmetrical=False, related_name='interested_by', blank=True)
    is_verified = models.BooleanField(default=False)
    last_seen = models.DateTimeField(null=True, blank=True)

    @property
    def is_online(self):
        if self.last_seen:
            now = timezone.now()
            return self.last_seen > now - datetime.timedelta(minutes=5)
        return False

    def __str__(self):
        return f"{self.full_name} ({self.user.username})"

class MatrimonyInterest(models.Model):
    from_profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='interests_sent')
    to_profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='interests_received')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('from_profile', 'to_profile')

class MatrimonyNotification(models.Model):
    to_profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='notifications')
    from_profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='sent_notifications')
    message = models.CharField(max_length=255)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

class Message(models.Model):
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_messages')
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        db_table = 'user_messages'
        ordering = ['timestamp']

    def __str__(self):
        return f"From {self.sender} to {self.receiver}"

# --- SIGNALS (Must be at the bottom, zero indentation) ---

@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    """Automatically create a profile when a User is created."""
    if created:
        Profile.objects.get_or_create(user=instance)
    else:
        # This ensures if User info changes, profile is updated
        if hasattr(instance, 'profile'):
            instance.profile.save()