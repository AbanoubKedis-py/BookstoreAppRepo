from django.contrib import admin
from .models import ExtendedUser, Address, UserDeletedData, OTPVerifications, Address
from .forms import AddressAdminForm, UserAuthenticationForm
    
class UserModelAdmin(admin.ModelAdmin):
    list_display = ['username', 'number_of_addressed']
    
class ModelDeactivateDeletePermission(admin.ModelAdmin):
    def has_delete_permission(self, request, obj=None):
        return False
    
class OTPVerificationsModelAdmin(admin.ModelAdmin):
    
    readonly_fields = ("otp", "otp_valid_until", "otp_expire_interval", "otp_type", "otp_user", "otp_message_sent", "otp_message_sent_at", "otp_message_sent_via","otp_verified_at", "otp_status",)
    list_display = ["otp", "otp_user", "otp_type", "otp_status", "otp_message_sent_at", "otp_verified_at"]
    search_fields = ("otp", "otp_user__username")
    list_filter = ("otp_type", "otp_status",)
    
    def has_add_permission(self, request):
        return False
    def has_change_permission(self, request, obj=None):
        return False
    def has_delete_permission(self, request, obj = None):
        return True
    
class AddressAdmin(admin.ModelAdmin):
    form = AddressAdminForm

# Register your models here.
admin.site.register(ExtendedUser, UserModelAdmin)
admin.site.register(UserDeletedData, ModelDeactivateDeletePermission)
admin.site.register(OTPVerifications, OTPVerificationsModelAdmin)
admin.site.register(Address, AddressAdmin)
admin.site.login_form = UserAuthenticationForm
