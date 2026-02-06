# from django.contrib import admin

# from profiles.models import Profile

# Register your models here.
# class ProfileAdmin(admin,ModelAdmin):
#     Profile_details = ['name','age','gender','city','photo','created_at']
#admin.site.register(Profile)

# class ProfileAdmin(admin.ModelAdmin):
#     list_display = ('id', 'full_name', 'email', 'show_interested')
#     readonly_fields = ('show_interested',)

#     def show_interested(self, obj):
#         return ", ".join(
#             [p.full_name for p in obj.interested_profiles.all()]
#         )

#     show_interested.short_description = "Interested Profiles"


from django.contrib import admin
from profiles.models import Profile

@admin.register(Profile)  # Properly registers Profile with ProfileAdmin
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('id', 'full_name', 'email', 'interested_count')
    readonly_fields = ('list_interested_users',)

    # Column in list view: Number of users interested in this profile
    def interested_count(self, obj):
        return obj.interested_by.count()
    interested_count.short_description = "Interested By (#)"

    # Field in detail view: List all users who marked interest
    def list_interested_users(self, obj):
        users = obj.interested_by.all()
        if users.exists():
            html = "<ul>"
            for u in users:
                html += f"<li>{u.full_name} ({u.email}) - {u.district}, {u.state}</li>"
            html += "</ul>"
            return html
        return "No one interested yet."
    list_interested_users.allow_tags = True
    list_interested_users.short_description = "Interested Users"


from .models import MatrimonyNotification

@admin.register(MatrimonyNotification)
class MatrimonyNotificationAdmin(admin.ModelAdmin):
    list_display = ('from_profile', 'to_profile', 'message', 'is_read', 'created_at')
    list_filter = ('is_read',)
