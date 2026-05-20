from django.contrib import admin

from .models import Address, Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone', 'email_verified')
    search_fields = ('user__username', 'user__email', 'phone')


@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = ('user', 'label', 'address_type', 'city', 'is_default')
    list_filter = ('address_type', 'is_default', 'country')
    search_fields = ('user__username', 'full_name', 'phone', 'city')

# Register your models here.
