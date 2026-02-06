from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import Profile  # Import your Matrimony Profile

@receiver(post_save, sender=User)
def manage_user_profile(sender, instance, created, **kwargs):
    """
    Automatically creates a Profile record whenever a new User is created.
    Also updates the Profile if the User object is saved.
    """
    if created:
        # The 'get_or_create' prevents the IntegrityError you saw earlier
        Profile.objects.get_or_create(user=instance)
    else:
        # Optional: Syncs profile if user is updated
        if hasattr(instance, 'profile'):
            instance.profile.save()