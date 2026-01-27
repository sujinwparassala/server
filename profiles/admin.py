from django.contrib import admin

from profiles.models import Profile

# Register your models here.
# class ProfileAdmin(admin,ModelAdmin):
#     Profile_details = ['name','age','gender','city','photo','created_at']
admin.site.register(Profile)

class ProfileAdmin(admin.ModelAdmin):
    list_display = ('id', 'full_name', 'email', 'show_interested')
    readonly_fields = ('show_interested',)

    def show_interested(self, obj):
        return ", ".join(
            [p.full_name for p in obj.interested_profiles.all()]
        )

    show_interested.short_description = "Interested Profiles"