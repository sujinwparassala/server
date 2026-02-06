from django.contrib import admin
from .models import Property, RealEstateProfile
from django.contrib.auth.models import User


@admin.register(Property)
class PropertyAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'transaction_type',
        'property_type',
        'price',
        'status',
    )

    list_filter = (
        'transaction_type',
        'property_type',
        'status',
    )

    search_fields = (
        'title',
        'location',
        'owner_name',
        'owner_phone',
    )


@admin.register(RealEstateProfile)
class RealEstateProfileAdmin(admin.ModelAdmin):
    list_display = (
        'user_id',
        'name',
        'email',
        'phone',
        'contact_subject',  # NEW
        'message_date',
        'is_completed',
    )

    list_filter = (
        'is_completed',
    )

    search_fields = (
        'name',
        'email',
        'phone',
        'user_id',
    )



    def get_search_results(self, request, queryset, search_term):
        queryset, use_distinct = super().get_search_results(
            request, queryset, search_term
        )

        users = User.objects.using('default').filter(
            username__icontains=search_term
        ).values_list('id', flat=True)

        queryset |= self.model.objects.using('realestate').filter(
            user_id__in=list(users)
        )

        return queryset, use_distinct