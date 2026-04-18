from django.urls import path, re_path
# to add the static dire of the project to the main setting file
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth.decorators import login_required
# add some views
from .field_value_autocomplete import (CountryAutocomplete, GovernorateDependentCountry, CityDependentGovernorate, 
                                       AdminAreaCountry, AdminAreaLocality)
from .views import (check_username_existence, check_email_existence, privacy_policy,check_phone_number_existence, 
                    verify_user_email_with_otp, resend_otp_email_verification, 
                    verify_with_another_email,add_or_update_user_profile_image, delete_user_profile_image, 
                    forget_password_otp, forget_password_resend_otp, verify_phone_number_using_otp, 
                    verify_phone_number_using_otp_resend, UserProfile, Login, Logout, UserSignup, 
                    AccessAndSecurityMiddlePage, AccessAndSecurity, ForgetPasswordEmailPhone, 
                    ChangeForgottenPassword, UserChangePassword, ChangeAccountHolderName, ChangeUsername, 
                    ChangeEmail, ChangePhoneNumber, UserAddressesList, UserAddAddress, MakeAddressAsDefault, 
                    RemoveAddress, GetAddUserFormFieldData, UserUpdateAddress)

app_name = "Users"

urlpatterns = [
    path("login/", Login.as_view(), name="login"),
    # path("logout/", UserLogOut.as_view(), name="logout"),
    path("signup_page/",UserSignup.as_view(), name="signup"),
    path("forget_password/", ForgetPasswordEmailPhone.as_view(), name="forget-password"),
    path("forget-password/<str:username>/otp-verification",forget_password_otp, name="forget-password-otp-verification"),
    path("forget-password/<str:username>/resend-otp",forget_password_resend_otp, name="forget-password-otp-resend"),
    path("change-password-forgotten/<str:username>/", ChangeForgottenPassword.as_view(), name="change-forgotten-password"),
    path("change-password/<str:username>/", login_required(UserChangePassword.as_view()), name="change-password"),
    path("profile/<str:username>/",login_required(UserProfile.as_view()), name="profile"),
    path("profile/<str:username>/access_and_security/", login_required(AccessAndSecurity.as_view()), name="access-and-security"),
    path("profile/<str:username>/access_and_security/change_name", login_required(ChangeAccountHolderName.as_view()), name="access-and-security-change-name"),
    path("profile/<str:username>/access_and_security/change_username", login_required(ChangeUsername.as_view()), name="access-and-security-change-username"),
    path("profile/<str:username>/access_and_security/change_email", login_required(ChangeEmail.as_view()), name="access-and-security-change-email"),
    path("profile/<str:username>/access_and_security/change_phone_number", login_required(ChangePhoneNumber.as_view()), name="access-and-security-change-phone-number"),
    path("profile/<str:username>/access_and_security_verify/", login_required(AccessAndSecurityMiddlePage.as_view()), name="access-and-security-verify"),
    path("profile/<str:username>/user_addresses_list/", login_required(UserAddressesList.as_view()), name="user-addresses"),
    path("privacy_policy/",privacy_policy, name="privacy-policy"),
    path("email_verification_otp_page/<str:username>/",verify_user_email_with_otp, name="email-verification-otp"),
    path("verify-phone-number-otp/",verify_phone_number_using_otp, name="phone-number-otp-verification"),
    path("verify-phone-number-otp-resend/",verify_phone_number_using_otp_resend, name="phone-number-otp-verification-resend"),
    path("resend_otp_email_verification/<str:username>/", resend_otp_email_verification, name="resend-otp-email-verification"),
    path("verify_another_email/<str:username>/", verify_with_another_email, name="verify-another-email-with-otp"),
    path("logout/<str:username>/", Logout.as_view(), name="logout"),
    # path("email_verification_otp_page/",verify_user_email_with_otp, name="email-verification-otp"),
    # Auto complete fields fro user address
    re_path('country-autocomplete/$',
        CountryAutocomplete.as_view(),
        name='country-autocomplete-form',),
    re_path('governorate-country-autocomplete/$',
        GovernorateDependentCountry.as_view(),
        name='governorate-country-autocomplete-form',),
    re_path('cites-governorate-autocomplete/$',
        CityDependentGovernorate.as_view(),
        name='cites-governorate-autocomplete-form',),

    re_path('country_autocomplete/$', CountryAutocomplete.as_view(), name="country-autocomplete"),
    re_path('admin_area_country_autocomplete/$', AdminAreaCountry.as_view(), name="admin-area-country-autocomplete"),
    re_path('admin_area_locality_autocomplete/$', AdminAreaLocality.as_view(), name="admin-area-locality-autocomplete"),
    
]

htmx_urlpattern = [
    path("check_username/", check_username_existence, name="check-username"),
    path("check_email/", check_email_existence, name="check-email"),
    path("check_phone_number/", check_phone_number_existence, name="check-phone-number"), 
    path("update_profile_image/<str:username>", add_or_update_user_profile_image, name="update-profile-image"),
    path("delete_profile_image/<str:username>", delete_user_profile_image, name="delete-profile-image"),

    # for add address
    path("profile/<str:username>/add_new_address", login_required(UserAddAddress.as_view()), name="add-new-address"),
    path("profile/<str:username>/<str:address_id>/update_address", login_required(UserUpdateAddress.as_view()), name="update-address"),
    path("profile/<str:username>/<str:address_id>/make_address_default", login_required(MakeAddressAsDefault.as_view()), name="make-address-default"),
    path("profile/<str:username>/<str:address_id>/remove_address", login_required(RemoveAddress.as_view()), name="remove-address"),
    path("profile/addresses/add_address_recipient_name_as_user_profile_name",login_required(GetAddUserFormFieldData.as_view(actions={'get':'get_user_full_name'})),name="get-user-profile-name"),
    path("profile/addresses/get_admin_areas_for_country_code_selected", login_required(GetAddUserFormFieldData.as_view(actions={'post':'get_admin_areas_for_selected_country'})),name="get-admin-areas-for-country-code-selected"),
    path("profile/addresses/get_localites_for_selected_admin_area", login_required(GetAddUserFormFieldData.as_view(actions={'post':'get_localites_for_selected_admin_area'})),name="get-localites-for-selected-admin-area"),
    path("profile/addresses/get_user_phone_number", login_required(GetAddUserFormFieldData.as_view(actions={'get':'get_user_phone_number'})),name="get-user-phone-number"),

    
]
urlpatterns += htmx_urlpattern

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[2])

