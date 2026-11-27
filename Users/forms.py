from django import forms
from django.contrib.auth.base_user import AbstractBaseUser
from .models import ExtendedUser, create_user_data_dictionary_cache, Address
from dal import autocomplete
from django.contrib.auth.forms import UserCreationForm,AuthenticationForm, PasswordChangeForm
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth import authenticate
from phonenumber_field.formfields import PhoneNumberField
from phonenumbers import parse, is_valid_number, CountryCodeSource
import phonenumbers
from django.core.validators import EmailValidator
from django.core.exceptions import ValidationError
from django.core.cache import cache
from django.utils.translation import get_language
from django.utils.translation import gettext_lazy as _
import re
from BooksStoreProjectSetting.language_country_system import get_supported_languages_for_country
from BooksStoreProjectSetting.models import Country, AdminArea

# class UserAddressAdminForm(forms.ModelForm):
#     class Meta:
#         model = Address
#         fields = ('__all__')
#         widgets = {
#             'country': autocomplete.ModelSelect2(url='Users:country-autocomplete-form'),
#             'governorate': autocomplete.ModelSelect2(url='Users:governorate-country-autocomplete-form', forward=['country']),
#             'city': autocomplete.ModelSelect2(url='Users:cites-governorate-autocomplete-form', forward=['governorate']),
#         }


class NewUserCreationForm(UserCreationForm):
    email = forms.EmailField(label=_("E-mail"), help_text=_("Enter a valid e-mail address.\\nThe e-mail has max character of 150.\\n"), widget=forms.TextInput(attrs={"placeholder":"To help css", "hx-post":f"/{get_language()[0:2]}/users/check_email/", "hx-trigger":"keyup","hx-swap":"outerhtml","hx-target":"#htmx-result-email-message"}))
    username = forms.CharField(label=_("Username"), help_text=_("Required 150 characters or fewer.\\nLetters, digits and @/./+/-/_ only.\\n"),  widget=forms.TextInput(attrs={"placeholder":"To help css","hx-post":f"/{get_language()[0:2]}/users/check_username/", "hx-trigger":"keyup","hx-swap":"outerhtml","hx-target":"#htmx-result-message"}))
    first_name = forms.CharField(label=_("First name"), widget=forms.TextInput(attrs={"placeholder":"To help css"}), help_text=_("Enter your first name, the first name must be less than 150 characters.\\n"))
    middle_name = forms.CharField(label=_("Middle name"), widget=forms.TextInput(attrs={"placeholder":"To help css"}), help_text=_("Enter your middle/father name, the middle/father name must be less than 150 characters.\\n"))
    last_name = forms.CharField(label=_("Last name"), widget=forms.TextInput(attrs={"placeholder":"To help css"}), help_text=_("Enter your last/family name, the last/family name must be less than 150 characters.\\n"))
    phone_number = PhoneNumberField(label=_("Phone number"), widget=forms.TextInput(attrs={"placeholder":"To help css","hx-post":f"/{get_language()[0:2]}/users/check_phone_number/", "hx-trigger":"keyup","hx-swap":"outerhtml","hx-target":"#htmx-result-message-for-phone-number"}), help_text=_("Enter your phone number.\\nThe phone number must start with your country code.\\n"))
    password1 = forms.CharField(label=_("Password"), widget=forms.TextInput(attrs={"placeholder":"To help css","type":"password"}), help_text=_("Your password can’t be too similar to your other personal information.\\nYour password must contain at least 8 characters.\\nYour password can’t be a commonly used password.\\nYour password can’t be entirely numeric.\\n"))
    password2 = forms.CharField(label=_("Confirm Password"), widget=forms.TextInput(attrs={"placeholder":"To help css","type":"password"}), help_text=_("Enter the same password as before, for verification.\\n"))
    radio_choice = {"1":_("Yes, i want"),"0":_("No, thanks")}
    vip_reader = forms.ChoiceField(label="", widget=forms.RadioSelect(attrs={"type":"radio"}), choices=radio_choice)
    agree_to_policy = forms.BooleanField(label="")
    save_password1 = None
    
    
    class Meta:
        model = ExtendedUser
        fields = ("username","first_name", "middle_name", "last_name", "email", "phone_number","password1","password2", "vip_reader", "agree_to_policy", "gender")
        
        
    def clean_username(self, *args, **kwargs):
        username = self.cleaned_data["username"]
        get_all_special_characters = re.findall(r"[^a-zA-Z\d\s]+", username)
        # will contain the not allowed special character if exists
        not_allowed_special_character = ""
        if len(get_all_special_characters) != 0:
            # Loop in the get_all_special_characters
            for char in get_all_special_characters[0]:
                # Check if the char exists in the list of allowed special char
                if char not in ('.',"@","+","-","_"):
                    not_allowed_special_character+= char
                
        if not_allowed_special_character != "":
            del get_all_special_characters
            raise forms.ValidationError(_("The username is not valid, because it's contain not allowed special character (%(not_allowed_char)s)") % {'not_allowed_char':not_allowed_special_character,})
        
        if get_user_model().objects.filter(username=username).exists():
            raise forms.ValidationError(_("This username is already exists"))
        return username
        
    def clean_first_name(self, *args, **kwargs):
        first_name = self.cleaned_data["first_name"]
        if first_name == "":
            raise forms.ValidationError(_("Please enter your first name, it's important."))
        return first_name
    
    def clean_middle_name(self, *args, **kwargs):
        middle_name = self.cleaned_data["middle_name"]
        if middle_name == "":
            raise forms.ValidationError(_("Please enter your middle name, it's important."))
        return middle_name
    
    def clean_last_name(self, *args, **kwargs):
        last_name = self.cleaned_data["last_name"]
        if last_name == "":
            raise forms.ValidationError(_("Please enter your last name, it's important."))
        return last_name
    
    def clean_email(self, *args, **kwargs):
        email = self.cleaned_data["email"]
        if email != "":
            try:
                EmailValidator(email)
                if get_user_model().objects.filter(email=email).exists():
                    raise forms.ValidationError(_("This email is already exists"))
            except ValidationError as e:
                if get_user_model().objects.filter(email=email).exists():
                    raise forms.ValidationError(_("This email is already exists"))
                else:
                    raise forms.ValidationError(_("The email is not valid"))
            else:
                return email
        else:
            raise forms.ValidationError(_("Please enter your email, it's important."))
        return email
    
    def clean_phone_number(self, *args, **kwargs):
        phone_number = self.cleaned_data["phone_number"]
        if phone_number != "":
            if get_user_model().objects.filter(phone_number=phone_number).exists():
                raise forms.ValidationError(_("This phone number is already exists"))
            return phone_number
        else:
            raise forms.ValidationError(_("Please enter your phone number, it's important."))
    
    def clean_agree_to_policy(self, *args, **kwargs):
        agree_to_policy = self.cleaned_data["agree_to_policy"]
        if agree_to_policy == False:
            raise forms.ValidationError(_("You must agree to our policy to register."))
        return agree_to_policy
    
    def clean_password1(self, *args, **kwargs):
        password1 = self.cleaned_data["password1"]
        self.save_password1 = password1
        error_list = []
        regex_not_contain_personal_info = rf"{self.data['username']}|{self.data['first_name']}|{self.data['middle_name']}|{self.data['last_name']}|{self.data['email']}|/{self.data['phone_number']}"
        regex_contain_upper_lower_number_symbols = r"(?=^.{8,}$)((?=.*\d)(?=.*\W+))(?![.\n])(?=.*[A-Z])(?=.*[a-z]).*$"
        get_matched_regex = re.findall(regex_not_contain_personal_info, password1,re.I)
        if password1 == "":
            error_list.append(_("Please enter your password, it's important"))
        if get_matched_regex != []:
            error_list.append(_("Your password must not contain any personal information"))
        if re.search(regex_contain_upper_lower_number_symbols, password1) == None:
            error_list.append(_("Your password must contain at least one uppercase letter, one lowercase letter, one number, and one special character"))
        if len(password1) < 8:
            error_list.append(_("Your password must contain at least 8 characters"))
        if error_list != []:
            del regex_not_contain_personal_info, regex_contain_upper_lower_number_symbols, get_matched_regex
            raise forms.ValidationError(forms.utils.ErrorList(error_list))
        else:
            del regex_not_contain_personal_info, regex_contain_upper_lower_number_symbols, get_matched_regex,error_list

        return password1
    
    
    def clean_password2(self, *args, **kwargs):
        password2 = self.cleaned_data['password2']
        if self.save_password1 != password2:
            raise forms.ValidationError(_("The two password dose not matches"))
        return password2
    
    
class UserAuthenticationForm(AuthenticationForm):
    # Editing the existing 
    username= forms.CharField(max_length=150, label=_("Username or Email"), help_text=_("Enter your username or your email"), widget=forms.TextInput(attrs={'placeholder':"any_test"}))
    password = forms.CharField(label=_("Password"), help_text=_("Enter your account password"), widget=forms.PasswordInput(attrs={'placeholder':"any_text"}))
    is_username = True
    username_if_user_use_email = None
    
    error_messages = {
        "invalid_login":_("""
                          Username/E-mail is not correct.
                          Please enter a correct %(username)s or E-mail and password.
                          Note that both fields are case-sensitive."
                          """)
        ,
        "inactive": _("This account is inactive."),
    }
    
    
    
    def clean(self):
        username = self.cleaned_data.get("username")
        password = self.cleaned_data.get("password")
        if username is not None and password:
            if self.is_username:
                self.user_cache = authenticate(
                    self.request, username=username, password=password
                )
            else:
                self.user_cache = authenticate(
                    self.request, username=self.username_if_user_use_email, password=password
                )
            if self.user_cache is None:
                raise self.get_invalid_login_error()
            else:
                self.confirm_login_allowed(self.user_cache)

        return self.cleaned_data
    
    def confirm_login_allowed(self, user):
        """
        Controls whether the given User may log in. This is a policy setting,
        independent of end-user authentication. This default behavior is to
        allow login by active users, and reject login by inactive users.

        If the given user cannot log in, this method should raise a
        ``ValidationError``.

        If the given user may log in, this method should return None.
        """
        if not user.is_active:
            raise ValidationError(
                self.error_messages["inactive"],
                code="inactive",
            )
        else:
            # create the user dict
            user_data_cache_dict = create_user_data_dictionary_cache(True, user.user_id)
            get_user_db_object = user_data_cache_dict["user_object"]
            user_data_cache_dict["selected_country"] = get_user_db_object.user_country
            user_data_cache_dict["supported_languages_for_country"] = get_supported_languages_for_country(user_data_cache_dict["selected_country"])
            # get the user addresses list
            user_data_cache_dict["user_addresses"] = None
            user_data_cache_dict["user_default_address"] = None
            # user_data_cache_dict["user_addresses"] = ExtendedUser.get_user_addresses_from_db_to_cache(Address, user.user_id)
            # default_address_obj = Address.objects.select_related("user").filter(user__user_id=user.user_id, is_default=True).first()
            # if default_address_obj is not None:
            #     user_data_cache_dict["user_default_address"] = ExtendedUser.make_all_relations_object_in_address_in_dict(default_address_obj)
            # else: user_data_cache_dict["user_default_address"] = None
            user_data_cache_dict["selected_language"] = get_user_db_object.user_preferred_language
            cache.set(f"{user.user_id}", user_data_cache_dict, None)
            cache.set(f"{user.username}", user, timeout=None)
            # For accessing the very secured page "access and security"
            get_access_and_security_verified = False
            cache.set(f"{user.user_id}_access_and_security_verified", get_access_and_security_verified, None)
            
            
class ChangeForgottenPasswordForm(forms.ModelForm):
    password = forms.CharField(label=_("Password"), widget=forms.TextInput(attrs={"placeholder":"To help css","type":"password"}), help_text=_("Your password can’t be too similar to your other personal information.\\nYour password must contain at least 8 characters.\\nYour password can’t be a commonly used password.\\nYour password can’t be entirely numeric.\\n"))
    password2 = forms.CharField(label=_("Confirm Password"), widget=forms.TextInput(attrs={"placeholder":"To help css","type":"password"}), help_text=_("Enter the same password as before, for verification.\\n"),)
    
    def clean_password2(self, *args, **kwargs):
        password2 = self.cleaned_data['password2']
        password1 = self.cleaned_data["password"]
        if password1 != password2:
            raise forms.ValidationError(_("The two password dose not matches"))
        return password2

    
    
    class Meta:
        model = ExtendedUser
        fields = ('password',)
        
        
class UserChangePasswordForm(PasswordChangeForm):
    old_password = forms.CharField(label=_("Old Password"),widget=forms.TextInput(attrs={"placeholder":"tt", "type":"password"}))
    new_password1 = forms.CharField(label=_("New password"), widget=forms.TextInput(attrs={"placeholder":"To help css","type":"password"}), help_text=_("Your password can’t be too similar to your other personal information.\\nYour password must contain at least 8 characters.\\nYour password can’t be a commonly used password.\\nYour password can’t be entirely numeric.\\n"))
    new_password2 = forms.CharField(label=_("New password confirmation"),widget=forms.TextInput(attrs={"placeholder":"tt", "type":"password"}))
    
class ChangeAccountHolderNameForm(forms.ModelForm):
    first_name = forms.CharField(label=_("First name"), widget=forms.TextInput(attrs={"placeholder":"To help css"}), help_text=_("Enter your first name, the first name must be less than 150 characters.\\n"))
    middle_name = forms.CharField(label=_("Middle name"), widget=forms.TextInput(attrs={"placeholder":"To help css"}), help_text=_("Enter your middle/father name, the middle/father name must be less than 150 characters.\\n"))
    last_name = forms.CharField(label=_("Last name"), widget=forms.TextInput(attrs={"placeholder":"To help css"}), help_text=_("Enter your last/family name, the last/family name must be less than 150 characters.\\n"))
    
    
    class Meta:
        model = ExtendedUser
        fields = ("first_name", "middle_name", "last_name")
        
class ChangeUsernameForm(forms.ModelForm):
    username = forms.CharField(label=_("Username"), help_text=_("Required 150 characters or fewer.\\nLetters, digits and @/./+/-/_ only.\\n"),  widget=forms.TextInput(attrs={"placeholder":"To help css","hx-post":f"/{get_language()[0:2]}/users/check_username/", "hx-trigger":"keyup","hx-swap":"outerhtml","hx-target":"#htmx-result-message"}))
    
    
    def clean_username(self, *args, **kwargs):
        username = self.cleaned_data["username"]
        get_all_special_characters = re.findall(r"[^a-zA-Z\d\s]+", username)
        # will contain the not allowed special character if exists
        not_allowed_special_character = ""
        if len(get_all_special_characters) != 0:
            # Loop in the get_all_special_characters
            for char in get_all_special_characters[0]:
                # Check if the char exists in the list of allowed special char
                if char not in ('.',"@","+","-","_"):
                    not_allowed_special_character+= char
                
        if not_allowed_special_character != "":
            del get_all_special_characters
            raise forms.ValidationError(_("The username is not valid, because it's contain not allowed special character (%(not_allowed_char)s)") % {'not_allowed_char':not_allowed_special_character,})
        
        if get_user_model().objects.filter(username=username).exists():
            raise forms.ValidationError(_("This username is already exists"))
        return username
    
    
    class Meta:
        model = ExtendedUser
        fields = ("username",)
        
        
class ChangeEmailForm(forms.ModelForm):
    email = forms.EmailField(label=_("E-mail"), help_text=_("Enter a valid e-mail address.\\nThe e-mail has max character of 150.\\n"), widget=forms.TextInput(attrs={"placeholder":"To help css", "hx-post":f"/{get_language()[0:2]}/users/check_email/", "hx-trigger":"keyup","hx-swap":"outerhtml","hx-target":"#htmx-result-email-message"}))
    
    
    def clean_email(self, *args, **kwargs):
        email = self.cleaned_data["email"]
        if email != "":
            try:
                EmailValidator(email)
                if get_user_model().objects.filter(email=email).exists():
                    raise forms.ValidationError(_("This email is already exists"))
            except ValidationError as e:
                if get_user_model().objects.filter(email=email).exists():
                    raise forms.ValidationError(_("This email is already exists"))
                else:
                    raise forms.ValidationError(_("The email is not valid"))
            else:
                return email
        else:
            raise forms.ValidationError(_("Please enter your email, it's important."))
        return email
    
    
    class Meta:
        model = ExtendedUser
        fields = ("email",)
        

class ChangePhoneNumberForm(forms.ModelForm):
    phone_number = PhoneNumberField(label=_("Phone number"), widget=forms.TextInput(attrs={"placeholder":"To help css","hx-post":f"/{get_language()[0:2]}/users/check_phone_number/", "hx-trigger":"keyup","hx-swap":"outerhtml","hx-target":"#htmx-result-message-for-phone-number"}), help_text=_("Enter your phone number.\\nThe phone number must start with your country code.\\n"))
    
    
    def clean_phone_number(self, *args, **kwargs):
        phone_number = self.cleaned_data["phone_number"]
        if phone_number != "":
            if get_user_model().objects.filter(phone_number=phone_number).exists():
                raise forms.ValidationError(_("This phone number is already exists"))
            return phone_number
        else:
            raise forms.ValidationError(_("Please enter your phone number, it's important."))
        return phone_number
    
    class Meta:
        model = ExtendedUser
        fields = ("phone_number",)
 


class UserAddAddressForm(forms.ModelForm):

    class Meta:
        model = Address
        fields = ("__all__")


class AddressAdminForm(forms.ModelForm):
    class Meta:
        model = Address
        fields = ('__all__')
        widgets = {
            "admin_area": autocomplete.ModelSelect2(url="Users:admin-area-country-autocomplete", forward=['country_code']),
            "locality": autocomplete.ModelSelect2(url="Users:admin-area-locality-autocomplete", forward=['admin_area']),
        }

class AddressForm(forms.ModelForm):
    use_required_attribute = False
    # Required fields
    recipient_name = forms.CharField(label=_("Recipient name"),help_text=Address.objects.help_text('recipient_name', False),widget=forms.TextInput(attrs={"placeholder":"To help css"}))
    phone_number = PhoneNumberField(label=_("Backup phone"),help_text=Address.objects.help_text('recipient_name', False),widget=forms.NumberInput(attrs={"placeholder":"To help css"}))
    address_type = forms.ChoiceField(label=_("Address type"),choices=Address.objects.address_type(),help_text=Address.objects.help_text('address_type', False))
    address_line1 = forms.CharField(label=_("Address line 1"),help_text=Address.objects.help_text('address_line1', False),widget=forms.TextInput(attrs={"placeholder":"To help css"}))
    country_code = forms.ModelChoiceField(label=_("Country"),queryset=Country.objects.all(), help_text=Address.objects.help_text('country_code', False))
    admin_area = forms.ModelChoiceField(label=_("Admin Area"),queryset=AdminArea.objects.filter(aa_type__aat_level=1), help_text=Address.objects.help_text('admin_area', False))
    locality = forms.ModelChoiceField(label=_("Locality"),queryset=AdminArea.objects.filter(aa_type__aat_level__gt = 1), help_text=Address.objects.help_text('locality', False))
    postal_code = forms.CharField(label=_("Postal code"),help_text=Address.objects.help_text('postal_code', False), widget=forms.TextInput(attrs={"maxlength":250,"placeholder":"To help css"}))
    radio_choice = {"1":_("Yes, i want"),"0":_("No, thanks")}
    is_default = forms.ChoiceField(label=_("Make as Default"), help_text=Address.objects.help_text('is_default', False), widget=forms.RadioSelect(attrs={"type":"radio"}), choices=radio_choice)
    # Not required fields
    # make the field not required using required=False attribute
    address_line2 = forms.CharField(label=_("Address line 2"),required=False,help_text=Address.objects.help_text('address_line2', False),widget=forms.TextInput(attrs={"placeholder":"To help css"}))
    metadata = forms.CharField(required=False, label=_("Additional instructions"), help_text=Address.objects.help_text("metadata", False), widget=forms.Textarea(attrs={"placeholder": " ", "class":"input-field textarea-field", "cols":5}))

    # save country for phone number prefix country validation
    save_country = None

    # save locality for postal code verification
    save_locality = None
    class Meta:
        model = Address
        fields = (
            'recipient_name',
            'country_code', 
            'phone_number',
            'address_type', 
            'address_line1', 
            'address_line2', 
            'admin_area', 
            'locality',
            'postal_code',
            'is_default',
            'metadata',
            )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # if the form called for update
        if self.instance and self.instance.pk:
            # we will do some data modification in the following fields (is_default, metadata)
            self.initial['is_default'] = 1 if self.instance.is_default else 0
            # in case tha the meta data is not initialized yet by user
            try:
                self.initial['metadata'] = self.instance.metadata['user-instructions']
            except:
                pass
        
    def clean_is_default(self):
        is_default = self.cleaned_data["is_default"]
        if bool(int(is_default)):
            is_default = True
        else:
            is_default = False
        return is_default
    
    def clean_metadata(self):
        metadata = self.cleaned_data["metadata"]
        if metadata == "":
            metadata = None
        else:
            metadata = {
                "user-instructions": metadata
            }
        return metadata
    
    def clean_country_code(self):
        country_code = self.cleaned_data["country_code"]
        self.save_country = country_code
        return country_code
    
    def clean_phone_number(self):
        country = self.save_country
        phone_number = self.cleaned_data["phone_number"]
        if (not country or country is None) or not phone_number:
            return phone_number
        try:
            row_data = self.data["phone_number"]

            country_phone_number_prefix = self.save_country.country_phone_code
            # Parse the raw input against the selected country
            parsed = parse(row_data, country_phone_number_prefix)

            # Check if the number is valid for the selected country
            if not is_valid_number(parsed):
                raise forms.ValidationError(_("'%(phone_number)s' is not a valid phone number for the selected country." % {"phone_number": phone_number}))

            # Check if the country code matches the selected country
            if str(parsed.country_code) != str(country_phone_number_prefix):
                raise forms.ValidationError(_("""
                    Phone number prefix +%(prefix_entered)s does not match the selected country (expected +%(country_prefix)s).
                    """) % {'prefix_entered':parsed.country_code, 'country_prefix':country_phone_number_prefix})
                
        except phonenumbers.phonenumberutil.NumberParseException:
            raise forms.ValidationError("Enter a valid phone number.")  
        
        return phone_number
    
    def clean_locality(self):
        locality = self.cleaned_data["locality"]
        self.save_locality = locality
        return locality
    
    def clean_postal_code(self):
        postal_code = self.cleaned_data["postal_code"]
        locality = self.save_locality
        if (not locality or locality is None) or not postal_code:
            return postal_code
        
        locality_postal_code_list = locality.aa_postal_code_list
        # using the index function to check if the postal code entered by user exists in the list or not
        try:
            locality_postal_code_list.index(postal_code)
        except:
            raise forms.ValidationError(_("The postal code you entered (%(postal_code)s) does not belong to the selected locality") % {'postal_code': postal_code})
        return postal_code
    
    

            