import os,uuid,json
# twilio for SMS service
from twilio.rest import Client
from twilio.base.exceptions import TwilioRestException

from django.contrib.auth.password_validation import validate_password
from django.db import models
from django.conf import settings
from django.contrib.auth.models import AbstractUser
from phonenumber_field.modelfields import PhoneNumberField
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.core.cache import cache
from django.utils import timezone
from django.utils.html import format_html
from django.utils.timezone import timedelta
from BooksStoreProjectSetting.models import Country, Governorate, Cites, SupportedLanguages, AdminArea
from django.dispatch import receiver
from django.db.models.signals import post_save, pre_delete, pre_save
from django.conf import settings
from django.utils.translation import gettext_lazy as _
from .utils import create_otp_with_interval, get_object_or_none
# background tasks using celery beat
from django_celery_beat.models import ClockedSchedule, PeriodicTask
import json

# import from another django apps
from BooksStoreProjectSetting.models import SupportedLanguages


# important functions
# will be executed to make the OTP status in OTPVerifications, cancelled if the user not use it in the determined time
def schedule_task_to_update_the_otp_status(otp_db_pk, otp_cache_key, period_in_minutes):
    clocked, _ = ClockedSchedule.objects.get_or_create(
        clocked_time = timezone.now() + timedelta(minutes=period_in_minutes)
    )
    PeriodicTask.objects.create(
        name = f"Update otp status for {otp_cache_key}-{otp_db_pk}",
        task = "Users.tasks.make_otp_status_cancelled_after_interval",
        clocked = clocked,
        one_off = True,
        args = json.dumps([otp_db_pk, otp_cache_key]),
    )
def get_formal_messages_from_cache(message_title):
    name = "messages_and_emails_forms_sent_to_user_text"
    all_formal_messages = cache.get(name)
    if all_formal_messages is not None:
        return all_formal_messages[message_title]
    
def send_otp_to_email_or_phone_when_user_ask(user, expiration_interval_time, for_email_confirmation=True, for_phone_confirmation=False, for_forget_password=False, send_by_email=True, set_task_schedule_time_minutes=10, cache_custom_key=""):
    """
    This function ta as a parameters the user_id and the expiration interval time 
    
    """
    # None modified parts
    # here whe use the function of otp creation to create a new otp
    otp_dict = create_otp_with_interval(expiration_interval_time)
        # Saving the new otp to the cache
    otp_updated_cache = {
            'user': user,
            'otp_data': otp_dict,
            'otp_expired': False,
    }
    # if the otp is for email confirmation
    if for_email_confirmation:
        # send the email to the user to verify it
        # get the formal message from cache
        formal_message = get_formal_messages_from_cache("email_verification")
        email_subject = formal_message.translated_text()
        message = str(formal_message.translated_description())
        # replace some text with data
        # replace the client name with the name of the user
        message = message.replace(str(_("[CLIENT NAME]")), f"{user.first_name} {user.last_name}")
        # replace the otp code with the real otp code
        message = message.replace(str(_("[OTP CODE]")), otp_dict["otp"])
        # replace link with real link
        message = message.replace("[LINK]", f"https://72bd-154-177-216-77.ngrok-free.app/users/email_verification_otp_page/{user.username}/")
        email_receiver = [user.email,]
        email_sender = settings.EMAIL_HOST_USER
        send_mail(email_subject,message, email_sender, email_receiver, fail_silently=False)
        # create a OTPVerifications instance fro the email sent with otp
        otp_verifications_instance = OTPVerifications.objects.create(otp_secret_key_id=otp_dict["secret_key"], otp=otp_dict["otp"], otp_valid_until=otp_dict["valid_til"], otp_expire_interval=otp_dict["interval"], otp_type="otp_email", otp_user=user, otp_message_sent=message, otp_message_sent_at=timezone.now(), otp_message_sent_via="email")
        otp_updated_cache["otp_verifications_instance"] = otp_verifications_instance
        # save to the cache
        cache.set(f"otp_{user.username}", otp_updated_cache, timeout=None)
        # set schedule tasks to make the otp status "cancelled" if user not use it in specified time
        schedule_task_to_update_the_otp_status(otp_verifications_instance.otp_secret_key_id, f"otp_{user.username}", set_task_schedule_time_minutes)
    if for_phone_confirmation:
        # get the formal message from cache
        formal_message = get_formal_messages_from_cache("phone_number_verification")
        # message subject
        email_subject = formal_message.translated_text() + "\n--------------------------------\n"
        # message body
        message = email_subject + str(formal_message.translated_description())
        # replace some text with data
        # replace the client name with the name of the user
        message = message.replace(str(_("[CLIENT NAME]")), f"{user.first_name} {user.last_name}")
        # replace the otp code with the real otp code
        message = message.replace(str(_("[OTP CODE]")), otp_dict["otp"])
        # replace link with real link
        message = message.replace("[LINK]", "https://72bd-154-177-216-77.ngrok-free.app/users/verify-phone-number-otp/")
        # send message here
        my_client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
        try:
            message_sent = my_client.messages.create(
                # body=message,
                content_sid='HX229f5a04fd0510ce1b071852155d3e75',
                content_variables='{"1":"409173"}',
                # content_variables='{"1":"' + message + '"}',
                from_ = f"whatsapp:{settings.TWILIO_PHONE_NUMBER}",
                to=f"whatsapp:{str(user.phone_number)}"
            )
            # create a OTPVerifications instance fro the email sent with otp
            otp_verifications_instance = OTPVerifications.objects.create(otp_secret_key_id=otp_dict["secret_key"], otp=otp_dict["otp"], otp_valid_until=otp_dict["valid_til"], otp_expire_interval=otp_dict["interval"], otp_type="otp_phone", otp_user=user, otp_message_sent=message, otp_message_sent_at=timezone.now(), otp_message_sent_via="sms")
            otp_updated_cache["otp_verifications_instance"] = otp_verifications_instance
            # save to the cache
            cache.set(cache_custom_key, otp_updated_cache, timeout=None)
            # set schedule tasks to make the otp status "cancelled" if user not use it in specified time
            schedule_task_to_update_the_otp_status(otp_verifications_instance.otp_secret_key_id, cache_custom_key, set_task_schedule_time_minutes)
        except TwilioRestException as e:
            return "Error\n" + str(e)
        
    
    
        
    if for_forget_password:
        # get the formal message from cache
        formal_message = get_formal_messages_from_cache("forget_password_verification")
        email_subject = formal_message.translated_text()
        message = str(formal_message.translated_description())
        # replace some text with data
        # replace the client name with the name of the user
        message = message.replace(str(_("[CLIENT NAME]")), f"{user.first_name} {user.last_name}")
        # replace the otp code with the real otp code
        message = message.replace(str(_("[OTP CODE]")), otp_dict["otp"])
        # replace link with real link
        # http://127.0.0.1:8000/en/users/forget-password/{user.username}/otp-verification
        message = message.replace("[LINK]", f"https://72bd-154-177-216-77.ngrok-free.app/en/users/forget-password/{user.username}/otp-verification")
        
        if send_by_email:
            email_receiver = [user.email,]
            email_sender = settings.EMAIL_HOST_USER
            send_mail(email_subject,message, email_sender, email_receiver, fail_silently=False)
            # create a OTPVerifications instance fro the email sent with otp
            otp_verifications_instance = OTPVerifications.objects.create(otp_secret_key_id=otp_dict["secret_key"], otp=otp_dict["otp"], otp_valid_until=otp_dict["valid_til"], otp_expire_interval=otp_dict["interval"], otp_type="otp_password", otp_user=user, otp_message_sent=message, otp_message_sent_at=timezone.now(), otp_message_sent_via="email")
            otp_updated_cache["otp_verifications_instance"] = otp_verifications_instance
            # save to the cache
            cache.set(f"otp_{user.username}_for_forget_password", otp_updated_cache, timeout=600)
            # set schedule tasks to make the otp status "cancelled" if user not use it in specified time
            # make_otp_status_cancelled_after_interval(otp_verifications_instance.otp_secret_key_id, f"otp_{user.username}", schedule=(set_task_schedule_time_minutes*60))
            schedule_task_to_update_the_otp_status(otp_verifications_instance.otp_secret_key_id, f"otp_{user.username}_for_forget_password", 10)
            
        else:
            pass


# global_db_temporary_variables
otp_emil_user_data_dic = {}

def create_user_data_dictionary_cache(is_authenticated, user_ip_or_id):
    if is_authenticated:
        return {
            "user_object": ExtendedUser.objects.get(user_id=user_ip_or_id),
            "selected_country": None,
            "supported_languages_for_country": [],
            "selected_language": None,
            "access_and_security_verified": False,
            "user_addresses": []
        }
    else:
        return {
            "selected_country": None,
            "supported_languages_for_country": [],
            "selected_language": None
        }
        

# function to help the db models
# Validate the img extension is .jpg, .png and .jpeg
def upload_user_profile_image(user , filename):
    """_summary_

    Args:
        user: take the username (Primary key)
        filename: take the photo

    Returns:
        a new path to store the image of the user profile
    """
    # return u'users_media/%s/images/%s/%s' % (str(user.username), str(timezone.now().strftime("/%Y/%m/%d")).replace('.' , '/'), filename)
    return f"""users_media/{user.username}/images/{timezone.now().strftime("%Y")}/{timezone.now().strftime("%m")}/{timezone.now().strftime("%d")}/{filename}"""

def validate_image_extensions(value) :
    ext = os.path.splitext(value.name)[1]  # [0] returns path+filename
    valid_extensions = ['.jpg', '.png', '.jpeg']
    if not ext.lower() in valid_extensions :
        raise ValidationError('Unsupported file extension.')


def get_model_instance_as_dict(instance):
     """
     Returns a dictionary containing all field names and their values
     for a given Django model instance.
     """
     data = {}
     for field in instance._meta.get_fields():
         # We only want concrete fields (columns in the database)
         # and not reverse relationships or ManyToMany fields directly here,
         # unless explicitly handled.
         if isinstance(field, models.Field):
             field_name = field.name
             field_value = getattr(instance, field_name)
             # Handle some common field types for better representation if needed
             if isinstance(field, models.DateTimeField) and field_value:
                 field_value = field_value.isoformat() # Convert datetime to string
             elif isinstance(field, models.ForeignKey) and field_value:
                 field_value = f"{field_value.pk}-{field_value.__str__()}" # Get primary key for foreign key relations
             # Add more specific type handling if necessary
             data[str(field_name)] = str(field_value)
     return data

# DB Model Manager class
class ExtendedUserManger(models.Manager):
    def get_all_supported_languages(self):
        get_get_all_supported_languages_from_cache = cache.get("supported_languages")
        if get_get_all_supported_languages_from_cache is not None:
            return get_get_all_supported_languages_from_cache
        else:
            del get_get_all_supported_languages_from_cache
            get_supported_languages = SupportedLanguages.objects.all()
            pass_to_dic_supported_languages = {}
            for db_obj in get_supported_languages:
                pass_to_dic_supported_languages[f'{db_obj.language_slug}'] = db_obj.language_name
            cache.set("supported_languages", pass_to_dic_supported_languages, timeout=None)
            return pass_to_dic_supported_languages

class AddressManager(models.Manager):
    def address_type(self):
        return (
            ("HOM", _("Home")),
            ("ORG", _("Organization")),
        )
    
    def help_text(self, field_name, form_admin=False):
        help_text_dict = {
            'user': {
                True: _("""Select the user on which you want to append this address.""")
            },
            'recipient_name': {
                False: _("""Enter the full name of the person receiving the package (e.g., Jane Doe).\\n
                         This field is required.\\n"""),
                True: _("""Enter the full name of the person receiving the package (e.g., Jane Doe).""")
            },
            'phone_number': {
                False: _("""Include your phone_number.\\n
                         We’ll only call if there’s an issue with your delivery.\\n
                         This field is required.\\n
                         """),
                True: _("""Include your area code. We’ll only call if there’s an issue with your delivery.""")
            },
            'address_type': {
                False: _("""Help us find you: Is this a Residential (Home) or Commercial (Business) address?\\n
                         This Field is required.\\n"""),
                True: _("""Help us find you: Is this a Residential (Home) or Commercial (Business) address?""")
            },
            'address_line1': {
                False: _("""Enter your house number and street name (e.g., 123 Maple St).\\n
                         You can also use this for P.O. boxes.\\n
                         \\nThis field is required.\\n"""),
                True: _("""Enter your house number and street name (e.g., 123 Maple St). You can also use this for P.O. boxes.""")
            },
            'address_line2': {
                False: _("""Use this line for your apartment, suite, unit, or building number (e.g., Apt 4B, Ste 200).\\n
                         This Field is optional.\\n"""),
                True: _("""Use this line for your apartment, suite, unit, or building number (e.g., Apt 4B, Ste 200).""")
            },
            'country_code': {
                False: _("""Select the destination country to update available provinces or states.\\n
                         This Field is required.\\n"""),
                True: _("""Select the destination country to update available provinces or states.""")
            },
            'country_code': {
                False: _("""Select the destination country to update available provinces or states.\\n
                         This Field is required.\\n"""),
                True: _("""Select the destination country to update available provinces or states.""")
            },
            'admin_area': {
                False: _("""Select your State, Province, or Region.\\n
                         This field is required.\\n"""),
                True: _("""Select your State, Province, or Region.""")
            },
            'locality': {
                False: _("""Enter your City or Town.\\n
                         This field is required"""),
                True: _("""Enter your City or Town.""")
            },
            'postal_code': {
                False: _("""Enter your ZIP or Postal code (e.g., 90210 or SW1A 1AA).\\n
                         This field is required.\\n"""),
                True: _("""Enter your ZIP or Postal code (e.g., 90210 or SW1A 1AA).""")
            },
            'is_default': {
                False: _("""Set this as your primary address for future orders.\\n"""),
                True: _("""Set this as your primary address for future orders.""")
            },
            'metadata': {
                False: _("""Provide specific delivery instructions, such as a gate code, hidden entrance, or where to leave the package if you’re not home.\\n"""),
                True: _("""Provide specific delivery instructions, such as a gate code, hidden entrance, or where to leave the package if you’re not home.""")
            },

        }
        try:
            return help_text_dict[field_name][form_admin]
        except:
            return ""

    

# Create your models here.
class ExtendedUser(AbstractUser):
    GENDERS = {"M":_("Male"),"F":_("Female")}
    SOCIAL_STATE = {"S":"Single","M":"Married"}
    user_id = models.UUIDField(editable=False, null=False, primary_key=True, default=uuid.uuid4)
    username = models.CharField(max_length=500, null=False, blank=False, unique=True, verbose_name="Username", help_text="Enter a new username")
    password = models.CharField(max_length=1000, null=False, blank=False, verbose_name="Password", help_text="Enter your password", validators=[validate_password])
    first_name = models.CharField(max_length=500, null=False, blank=False, verbose_name="First name", help_text="Enter your first name")
    middle_name = models.CharField(max_length=500, null=False, blank=False, verbose_name="Middle name", help_text="Enter your Middle name")
    last_name = models.CharField(max_length=500, null=False, blank=False, verbose_name="Last name", help_text="Enter your last/family name")
    email = models.EmailField(max_length=512, null=False, blank=False, verbose_name="E-mail", help_text="Enter your email", unique=True)
    phone_number = PhoneNumberField(null=False, blank=False, unique=True,verbose_name = "Phone number", help_text="Enter her your phone number")
    gender = models.CharField(max_length=1, null=False, blank=False, verbose_name=_("Gender"), help_text=_("Select your gender"), choices=GENDERS)
    social_state = models.CharField(max_length=1, null=False, blank=False, verbose_name="Social state", help_text="Select your social state single or married", choices=SOCIAL_STATE)
    profile_img = models.ImageField(validators=[validate_image_extensions], upload_to=upload_user_profile_image, blank=True, verbose_name="Profile Image", help_text="If you want, you can add a profile image")
    number_of_addressed = models.PositiveBigIntegerField(editable=False, null=False, default=0)
    is_client_vip = models.BooleanField(default=False, null=False, blank=False, verbose_name="Is prime", help_text="Click if the client is prime")
    is_have_read_policy = models.BooleanField(verbose_name="User reed policy", default=False, blank=False, null=False)
    is_have_active_email = models.BooleanField(editable=False, default=False, null=False)
    is_have_active_phone = models.BooleanField(editable=False, default=False, null=False)
    user_preferred_language = models.ForeignKey(SupportedLanguages, null=True, blank=False, verbose_name="Preferred Language", on_delete=models.SET_NULL)
    user_country = models.ForeignKey(Country, blank=False, null=True, verbose_name="Country", help_text="Select your Country", on_delete=models.SET_NULL)
    
    
    class Meta:
        verbose_name_plural="Users"
    
    
    
    def __str__(self):
        if self.gender == "F":
            if self.social_state == "S":
                return f"User {self.username} | Mrs. {self.first_name} {self.last_name}"
            else:
                return f"User {self.username} | Miss. {self.first_name} {self.last_name}"
        else:
            return f"User {self.username} | Mr. {self.first_name} {self.last_name}"
        
    def validate_image(self, value):
        ext = os.path.splitext(value)[1]  # [0] returns path+filename
        valid_extensions = ['.jpg', '.png', '.jpeg']
        if not ext.lower() in valid_extensions :
            return False
        else:
            return True
        
    @staticmethod
    def get_user_addresses_from_db_to_cache(class_obj,user_id, address_model=None, return_default=False):
        """
        This function will search in the DB for all user addresses using the user_id which is the primary key

        Args:
            user_id (uuid4): the id of the user

        Returns:
            list: will return a list of address object that belong to the user if exists, otherwise will return empty string
        """
        if not return_default:
            # get all not default address addresses for that user
            user_addresses = class_obj.objects.select_related("user").filter(user__user_id=user_id)
            # check if the user already added addresses
            if user_addresses.exists():
                # create the addresses list in which, each item will be a dict that contain the address obj and the related data objs like country, city, etc..
                addresses_list_dict = {}
                # Loop inside the objects
                for user_address in user_addresses:
                    # get only the not default addresses
                    if not user_address.is_default:
                        addresses_list_dict[f"{user_address.address_id}"] = ExtendedUser.make_all_relations_object_in_address_in_dict(user_address)
                # will return a list of addresses that belong to that user
                return addresses_list_dict
            else:
                # will return empty dict, which means that there is no addresses found for that user
                return {}
        #default address            
        else:
            # get the default address for that user
            user_default_address = class_obj.objects.select_related("user").filter(user__user_id=user_id).filter(is_default=True)
            if user_default_address.exists():
                return ExtendedUser.make_all_relations_object_in_address_in_dict(user_default_address.first())
            else:
                return {}

    @staticmethod
    def make_all_relations_object_in_address_in_dict(address_obj, dict_key_form="address_"):
        # get all the related objects of the address and put them in a dict
        address_dict = {f"{dict_key_form}obj": address_obj}
        # get the country object
        for field in address_obj._meta.get_fields():
            # We only want concrete fields (columns in the database)
            # and not reverse relationships or ManyToMany fields directly here,
            # unless explicitly handled.
            if isinstance(field, models.Field):
                field_name = field.name
                field_value = getattr(address_obj, field_name)
                # get all the address foreign objects
                if isinstance(field, models.ForeignKey) and field_value:
                     address_dict.update({f"{dict_key_form+field_name}": field_value})
        return address_dict

    @staticmethod
    def change_default_address(new_address_obj, user_id):
        """
        This method will change the default address second to the following criteria:
        1: will search for the old default address in the cache
        2: If there is no old default address will put the new address one inside it
        3: Remove the new default address from the none default address list
        4: Put the new address to the address default part in the user data dic in cache
        Note: This method will work on the data comes from the db
        """
        # Update the address wanted to be default
        new_address_obj.is_default = True
        # this is block the signal post save, to resolve the conflict if been called from inside the post save signal
        post_save.disconnect(update_user_address_list_in_user_data_cache, sender=Address)
        new_address_obj.save()
        post_save.connect(update_user_address_list_in_user_data_cache, sender=Address)
        # get all user data from cache
        address_data_dict = cache.get(str(user_id))
        if address_data_dict["user_default_address"] is not None:
            # update the old default address in db making the is_default_attr_false
            obj = address_data_dict["user_default_address"]["address_obj"]
            obj.is_default = False
            obj.save()
            try:
                # remove the new default address form the non default addresses dict if exists
                address_data_dict["user_addresses"].pop(str(new_address_obj.address_id))
            except:
                pass
            # add the new default address to the user_default_address
            address_data_dict["user_default_address"] = ExtendedUser.make_all_relations_object_in_address_in_dict(new_address_obj)
            # also add the old address to the addresses dict in the cache
            address_data_dict["user_addresses"][f"{obj.address_id}"] = ExtendedUser.make_all_relations_object_in_address_in_dict(obj)
        else:
            # put the new default address in the cache
            address_data_dict["user_default_address"] = ExtendedUser.make_all_relations_object_in_address_in_dict(new_address_obj)
            # delete the default address from not default addresses dict if exists
            try:
                address_data_dict["user_addresses"].pop(str(new_address_obj.address_id))
            except:
                pass
        # update cache
        cache.delete(str(user_id))
        cache.set(str(user_id), address_data_dict, timeout=None)
    
    @staticmethod
    def get_address_from_cache_or_db(user_id=None, address_id=None, class_obj=None):
        """
        This method will return the object id second to the following criteria:
        1° Search for the object in the cache
            In this operation will search in the user default address or user non default address dict
        2° Search for the object in the DB
        Note:
        if you want to search for the object directly in db make the user_id none
        otherwise but values a the both
        """
        # Check if the the class_obj and (user_id or address_id) parameters are not none
        if class_obj is not None and (user_id is not None or address_id is not None):
            # check if there is an obligation to search for the object in db
            if user_id is None and address_id is not None:
                # If the object dose not exits in db return none
                return get_object_or_none(address_id, class_obj)
            #  check if the user_id and address_id parameters are not empty
            elif user_id and address_id is not None:
                # search in the cache
                user_data = cache.get(str(user_id))
                # search in the user_addresses dict first
                try:
                    return user_data["user_addresses"][str(address_id)]["address_obj"]
                # search in the user_default_address
                except:
                    user_default_address = user_data["user_default_address"]
                    if user_default_address is not None and user_data["user_default_address"]["address_obj"].address_id == address_id:
                        return user_data["user_default_address"]["address_obj"]
                    # search in the db
                    else:
                        return get_object_or_none(address_id, class_obj)
        else:
            return None

    @staticmethod
    def add_new_address_to_user_data_cache(address_obj, user_id, return_ = False):

        """
        This method is used to add a new address obj to a specific user second to the following criteria:
        1. check if the the address is default
        2. add the address to the users_addresses 
        """
        if address_obj.is_default:
            ExtendedUser.change_default_address(address_obj, user_id)
        else:
            user_data = cache.get(str(user_id))
            user_data["user_addresses"][str(address_obj.address_id)] = ExtendedUser.make_all_relations_object_in_address_in_dict(address_obj)
            if not return_:
                cache.delete(str(user_id))
                cache.set(str(user_id), user_data, None)
            else:
                return user_data

    @staticmethod    
    def update_address_in_cache(address_obj, user_id):
        """
        This method will update the address data in cache second to the following criteria:
        1: check if that address is default but updated to be not default 
        2: update the address data in the user addresses non default list
        """
        # get user data dict from cache
        user_data = cache.get(str(user_id))
        # check if there is a default address saved in cache
        if user_data["user_default_address"] is not None:
            # check if the address updated exists was default but changed to be not
            if user_data["user_default_address"]["address_obj"].address_id == address_obj.address_id and not address_obj.is_default:
                # add the user not default obj to the user_address dict and save it in user_data dict
                user_data = ExtendedUser.add_new_address_to_user_data_cache(address_obj, user_id, return_= True)
                # but null
                user_data["user_default_address"] = None
                # add that address to the non default user addresses dict
            # check if the updated address is changed to be default
            elif user_data["user_default_address"]["address_obj"].address_id != address_obj.address_id and address_obj.is_default:
                # change the default address
                ExtendedUser.change_default_address(address_obj, user_id)
                return True
            # the address is default and still
            elif user_data["user_default_address"]["address_obj"].address_id == address_obj.address_id and address_obj.is_default:
                user_data["user_default_address"] = ExtendedUser.make_all_relations_object_in_address_in_dict(address_obj)
            # address not default and not exists in the 
            else:
                user_data["user_addresses"][str(address_obj.address_id)] = ExtendedUser.make_all_relations_object_in_address_in_dict(address_obj)
                
        # there was no default address save in the cache
        else:
            # add the updated default address to the default address data that was empty
            if address_obj.is_default:
                user_data["user_default_address"] = ExtendedUser.make_all_relations_object_in_address_in_dict(address_obj)
                # remove the default user for the normal addresses if exists
                try:
                    user_data["user_addresses"].pop(str(address_obj.address_id))
                except:
                    pass
            # add it normally to the non default address dict
            else:
                user_data["user_addresses"][str(address_obj.address_id)] = ExtendedUser.make_all_relations_object_in_address_in_dict(address_obj)
        # update the cache
        cache.delete(str(user_id))
        cache.set(str(user_id), user_data, None)

    @staticmethod
    def delete_address_in_cache(address_obj, user_id):
        """
        This method delete the address_obj from the cache second to the following criteria:
        1: check if the address is default
        2: delete the object from the cache
        """
        # get the user data dict
        user_data  = cache.get(str(user_id))
        # check if the address is default
        if address_obj.is_default:
            user_data["user_default_address"] = None
        else:
            user_data["user_addresses"].pop(str(address_obj.address_id))
        # update the cache
        cache.delete(str(user_id))
        cache.set(str(user_id), user_data, None)





        
class UserDeletedData(models.Model):
    user_deleted_data_id = models.UUIDField(primary_key=True, null=False, default=uuid.uuid4, editable=False)
    user_id = models.UUIDField(blank=False, null=False, verbose_name="User_id", unique=True)
    user_deleted_addresses = models.JSONField(null=True, blank=True)
    
    class Meta:
        verbose_name_plural = "Deleted User Data"
        verbose_name = "Deleted User Data"
        ordering = ("user_id",)
        
    def __str__(self):
        return f"{self.user_id} | {self.user_deleted_addresses[f'{self.user_id}'][0]['username']}"
        
        
class UserAddress(models.Model):
    address_id = models.UUIDField(primary_key=True, null=False, editable=False, default=uuid.uuid4)
    user = models.ForeignKey(ExtendedUser, on_delete=models.CASCADE, blank=False, null=True, verbose_name="Select User", help_text="Select the user", related_name="address_user")
    full_name = models.CharField(max_length=30, blank=False, null=False, verbose_name="Full name", help_text="Enter your full name for the owner of the address")
    phone_number = PhoneNumberField(blank=True, null=True, verbose_name=_("Backup phone"), help_text=_("Enter your backup phone number"))
    building_number = models.CharField(max_length=30, blank=False, null=False, verbose_name="Building number", help_text="Enter your building number")
    floor_number = models.CharField(max_length=30, blank=False, null=False, verbose_name="Floor number", help_text="Enter your floor number")
    apartment_number = models.CharField(max_length=30, blank=False, null=False, verbose_name="Apartment number", help_text="Enter your apartment number")
    street_name = models.CharField(max_length=200, blank=False, null=False, verbose_name="Street name", help_text="Enter your street number")
    postal_code = models.CharField(max_length=30, blank=False, null=False, verbose_name="Postal code", help_text="Enter your postal code")
    neighborhood = models.CharField(max_length=200, blank=False, null=False, verbose_name="Neighborhood/Zone name", help_text="Enter your neighborhood/zone name")
    city = models.ForeignKey(Cites, blank=False, null=False, verbose_name="Select city", help_text="Select your city", on_delete=models.PROTECT)
    country = models.ForeignKey(Country, on_delete=models.PROTECT, verbose_name="Select country", related_name="address_country", blank=False, null=False)
    governorate = models.ForeignKey(Governorate, on_delete=models.PROTECT, verbose_name="Select governorate", related_name="address_country_governorate", blank=False, null=False)
    additional_instruction = models.TextField(max_length=10000, blank=True, null=True, verbose_name="Additional instruction", help_text="Add additional instruction")
    is_default = models.BooleanField(blank=False, null=False, default=False, verbose_name=_("Default address"), help_text=_("Do you want to make this address as default?"))
    
    class Meta:
        verbose_name_plural = "User Addresses"
        verbose_name = "Address"
        
        
    def __str__(self):
        return f"{self.user.username}| {self.full_name}, {self.street_name}, {self.governorate}, {self.country}"
    
    # give the option to stop the dispatch signals
    def save(self, dispatch_signal=True, **kwargs):
        self.save_base(raw=not dispatch_signal, **kwargs)
    

    
        
        
    
    # def save(self, *args, **kwargs):
    #     num_of_addresses = self.user.number_of_addressed
    #     ExtendedUser.objects.filter(self.user.)
    #     super(UserAddress, self).save(*args, **kwargs)
    
class Address(models.Model):
    objects = AddressManager()
    address_id = models.UUIDField(primary_key=True, editable=False, default=uuid.uuid4)
    user = models.ForeignKey(ExtendedUser, blank=False, null=False, on_delete=models.CASCADE, verbose_name=_("Username"), help_text=_("Select the user for this address"))
    recipient_name = models.CharField(max_length=255, verbose_name=_("Recipient name"), help_text=objects.help_text('recipient_name', True),blank=False, null=False)
    phone_number = PhoneNumberField(blank=True, null=True, verbose_name=_("Backup phone"), help_text=objects.help_text('phone_number', True))
    address_type = models.CharField(max_length=3, verbose_name=_("Address type"), help_text=objects.help_text('address_type',True), choices=objects.address_type, blank=False)
    address_line1 = models.CharField(max_length=255, verbose_name=_("Address line 1"), help_text=objects.help_text('address_line1',True), blank=False, null=False)
    address_line2 = models.CharField(max_length=255, verbose_name=_("Address line 2"), help_text=objects.help_text('address_line2',True), blank=True, null=True)
    country_code = models.ForeignKey(Country, verbose_name=_("Country"), help_text=objects.help_text('country_code',True), on_delete=models.DO_NOTHING, blank=False)
    admin_area = models.ForeignKey(AdminArea, verbose_name=_("Admin Area"), help_text=objects.help_text('admin_area',True), limit_choices_to={'aa_type__aat_level': 1}, on_delete=models.DO_NOTHING, blank=False, related_name="address_admin_area")
    locality = models.ForeignKey(AdminArea, verbose_name=_("Locality"), help_text=objects.help_text('locality',True), limit_choices_to={'aa_type__aat_level__gt': 1}, on_delete=models.DO_NOTHING, blank=False, related_name="address_locality")
    postal_code = models.CharField(max_length=50, verbose_name=_("Postal code"), help_text=objects.help_text('postal_code',True), blank=False, null=False)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, verbose_name=_("Latitude"), help_text=_("Enter the latitude"), blank=True, null=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, verbose_name=_("Longitude"), help_text=_("Enter the longitude"), blank=True, null=True)
    metadata = models.JSONField(verbose_name=_("Additional Information"), help_text=objects.help_text('metadata',True), blank=True, null=True)
    is_default = models.BooleanField(blank=False, null=False, default=False, verbose_name=objects.help_text('is_default',True), help_text=_("Do you want to make this address as default?"))

    def get_address_type_choices(self):
        get_all_types = tuple(Address.objects.address_type())
        for type in get_all_types:
            if type[0] == self.address_type:
                return type[1]
        return "None"


class OTPVerifications(models.Model):
    # the otp secret key will be the primary key of this table as it's unique
     otp_secret_key_id = models.CharField(max_length=64, null=False, editable=False, primary_key=True)
     otp = models.CharField(max_length=10, null=False, blank=False, verbose_name=(_("OTP code")))
     otp_valid_until = models.DateTimeField(blank=False, null=False, verbose_name=_("OTP valid until"))
     otp_expire_interval = models.PositiveIntegerField(blank=False, null=False, verbose_name=_("OTP expiration interval"), help_text=_("The OTP expiration interval is in minutes"))
     OTP_TYPE = (
         ("otp_email", _("Email verification")),
         ("otp_phone", _("Phone number verification")),
         ("otp_password", _("Forget password verification")),
         ("otp_auth", _("Authentication")),
     )
     otp_type = models.CharField(max_length=16, blank=False, null=False, verbose_name=_("OTP verification type"), choices=OTP_TYPE)
     otp_user = models.ForeignKey(ExtendedUser,null=False, blank=False, on_delete=models.CASCADE, verbose_name=_("User"), related_name="otp_users")
     otp_message_sent = models.TextField(verbose_name=_("Message OTP sent to user"), max_length=10000, blank=False, null=False)
     otp_message_sent_at = models.DateTimeField(null=False, blank=False, default=timezone.now, verbose_name=_("OTP message sent at"))
     OTP_MESSAGE_SENT_VIA = (
         ("email", _("E-mail")),
         ("sms", _("Phone SMS")),
     )
     otp_message_sent_via = models.CharField(max_length=32, blank=False, null=False, verbose_name=_("OTP message sent via"), choices=OTP_MESSAGE_SENT_VIA)
     otp_verified_at = models.DateTimeField(null=True, blank=True, verbose_name=_("OTP verified at"))
     OTP_STATUS = (
         ("confirmed", _("Confirmed")), # user has verified the OTP in the allowed period
          ("hold", _("On hold")), # User not verified yet the OTP, but still at the allowed period
          ("cancelled", _("Cancelled")), # User not verified the OTP and the allowed period is finished (The otp expiration interval is max 10 minutes)
          ("expired",_("Expired")), # When otp is expired
          ("error_session", _("Error occurred during otp verification process (Invalid session error)"),), # An error occurred in system
     )
     otp_status = models.CharField(max_length=255, blank=False, null=False, choices=OTP_STATUS, default="hold", verbose_name=_("OTP status"))
     otp_json = models.JSONField(null=True, blank=True,)
     
     
     def __str__(self):
         return _("OTP number: (%(otp)s), for user (%(user)s)") % {"otp": self.otp, "user":self.otp_user.username}
   
  

    
    


# DB Signals
# Post save signals
# Post save signal for update the field "number_of_addressed" in db model "ExtendedUser", when the user add new address
@receiver(post_save, sender=Address)
def update_num_of_addresses_on_create_new_address_for_user(sender, instance, **kwargs):
    # Increase the number of address the user have, when create new address
    get_recent_number_of_addressed = ExtendedUser.objects.get(pk=instance.user.pk).number_of_addressed
    if kwargs.get("created"):
        get_recent_number_of_addressed += 1
        ExtendedUser.objects.filter(pk=instance.user.pk).update(number_of_addressed=get_recent_number_of_addressed)
        # add the new address obj to cache
        ExtendedUser.add_new_address_to_user_data_cache(instance, instance.user.user_id)

        del get_recent_number_of_addressed

@receiver(post_save, sender=Address)      
def update_user_address_list_in_user_data_cache(sender, instance, **kwargs):
    """
    In this db signal the user list addresses inside the user data cache dict will be update on create and updated
    """
    # update the user addresses list in the user data dict in cache
    ExtendedUser.update_address_in_cache(instance, instance.user.user_id)

        
        
# Create otp and send it by email when a new user is created
@receiver(post_save, sender=ExtendedUser)
# This function is responsible for sending and email to the new user with an otp to verify the email
def create_otp_and_send_email_when_user_created(sender, instance, created, **kwargs):
    # check if the post save signal is for new user created
    if created:
        # if this new user is a super user, so we will another codes
        if instance.is_superuser:
            pass
        # if normal user (not an admin)
        else:
            # send email
            send_otp_to_email_or_phone_when_user_ask(instance, 2)
            # # set the interval time of expiration otp to 2 minutes 
            # expiration_interval = 2
            # # create and return, the otp code, the secret key, the validation of the code until, and the expiration_interval, in a form of a python dictionary
            # otp_data = create_otp_with_interval(expiration_interval)
            # # create data dictionary to save it in cache
            # cache_dictionary_otp = {
            #     'user':instance,
            #     'otp_data': otp_data,  
            # }
            # # we will store this dic otp_emil_user_data_dic in db model called LastStavedJSON, that take only one record of type json
            
            # # send the email to the user
            # email_subject = "Email verification"
            # message = f"""
            # Hi {instance.first_name} {instance.last_name}, here is your OTP ({otp_data['otp']})\n
            # Il will expire in {expiration_interval} minute.\n
            # you can go to the activation page using this link: http://127.0.0.1:8000/users/email_verification_otp_page/{instance.username}
            # """
            # email_receiver = [instance.email,]
            # email_sender = settings.EMAIL_HOST_USER
            # # print("OTP = ", otp_data["otp"])
            # send_mail(email_subject,message, email_sender, email_receiver, fail_silently=False)
            # # create a OTPVerifications instance fro the email sent with otp
            # otp_verifications_instance = OTPVerifications.objects.create(otp_secret_key_id=otp_data["secret_key"], otp=otp_data["otp"], otp_valid_until=otp_data["valid_til"], otp_expire_interval=otp_data["interval"], otp_type="otp_email", otp_user=instance, otp_message_sent=message, otp_message_sent_at=timezone.now(), otp_message_sent_via="email")
            # cache_dictionary_otp["otp_verifications_instance"] = otp_verifications_instance
            # # save to the cache
            # cache.set(f"otp_{instance.username}", cache_dictionary_otp, timeout=None)
        
# Pre delete signals
@receiver(pre_delete, sender=Address)
def update_num_of_addresses_on_user_delete(sender, instance, **kwargs):
    # Decrease the number of address the user have, when delete an address
    get_recent_number_of_addressed = ExtendedUser.objects.get(pk=instance.user.pk).number_of_addressed
    get_recent_number_of_addressed -= 1
    ExtendedUser.objects.filter(pk=instance.user.pk).update(number_of_addressed=get_recent_number_of_addressed)
    del get_recent_number_of_addressed
    
@receiver(pre_delete, sender=Address)
def store_all_user_address_when_user_delete(sender, instance, **kwargs):
    user_id = instance.user.user_id
    if UserDeletedData.objects.filter(user_id = user_id).exists():
        get_exists_delete_user_address = UserDeletedData.objects.get(user_id = user_id).user_deleted_addresses
        get_exists_delete_user_address[f"{user_id}"].append(
            get_model_instance_as_dict(instance))
        UserDeletedData.objects.filter(user_id = user_id).update(user_deleted_addresses = get_exists_delete_user_address)
    else:
        # Store all address data as JSON on the record when user deleted
        user_deleted_addresses = {str(user_id): [
            get_model_instance_as_dict(instance)]}
        UserDeletedData.objects.create(user_deleted_addresses=user_deleted_addresses, user_id=user_id)
        del user_deleted_addresses
    # update the cache by removing the object
    ExtendedUser.delete_address_in_cache(instance, user_id)
        
        
# update the cache when user is updated
@receiver(post_save, sender=ExtendedUser)
def update_user_cache(sender, instance, created, **kwargs):
    if not created:
        user_data_cache_dict = {}
        try:
            user_data_cache_dict = cache.get(f"{instance.user_id}")
        except:
          pass
        # check that user_data_cache_dict contains dictionary not None
        if user_data_cache_dict == None: 
            user_data_cache_dict = {}
        get_user_db_object = instance
        user_data_cache_dict["user_object"] = instance
        user_data_cache_dict["selected_country"] = get_user_db_object.user_country
        user_data_cache_dict["supported_languages_for_country"] = [language for language in SupportedLanguages.objects.filter(country=user_data_cache_dict["selected_country"])]
        user_data_cache_dict["selected_language"] = get_user_db_object.user_preferred_language
        cache.set(f"{instance.user_id}", user_data_cache_dict, None)
        