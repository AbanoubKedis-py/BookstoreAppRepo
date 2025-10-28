import re, subprocess
from iso639 import Lang
from django.forms.models import model_to_dict
from django.db import models
from django.core.exceptions import ValidationError
from django.core.cache import cache
from django.core.validators import FileExtensionValidator, MaxValueValidator, MinValueValidator
from django.db.models import QuerySet
import uuid
from django.dispatch import receiver
from django.template.defaultfilters import slugify
from django.db.models.signals import post_save, pre_save, pre_delete
import os
from django.core.exceptions import ValidationError
from django.core.cache import cache
from django.utils.translation import gettext_lazy as _
from django.utils.translation import activate, get_language
from modeltrans.fields import TranslationField

from django.utils import timezone
from django.utils.html import format_html
from .language_json_method import create_get_update_delete_language_from_json_file
# from django.utils.translation import templatize
from django.conf import settings
from .middleware import get_current_user
from .validators import ValidateAALevelMustBe, validate_image_extensions


def upload_website_image_to(instance, filename):
    
    return f"""bookstore_project_setting_media/images/web_site_images/{instance.wpn.wpn_name}/{filename}"""


def validate_aa_level_must_be_1(value):
    # aa = admin area
    # aat = admin area type
    aat = AdminAreaType.objects.get(pk=value)
    if aat.aat_level != 1:
        raise ValidationError(_("Value (%(value)d) is not valid. The admin area type level must be 1.") % {"value": aat.aat_level})


# Create your models here.

# This type of models can be used to add to any db model the repeated fields
class ExtraFieldsForRecordCRUD(models.Model):
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Created at"), help_text=_("The date and time when this record was created"))
    updated_at = models.DateTimeField(null=True, blank=True, verbose_name=_("Updated at"), help_text=_("The date and time when this record was last updated"))
    updated_map = models.JSONField(default=dict, verbose_name=_("Updated fields"), help_text=_("A map of the fields that were updated"))
    deleted_at = models.DateTimeField(null=True, blank=True, verbose_name=_("Deleted at"), help_text=_("The date and time when this record was deleted"))
    
    class Meta:
        abstract = True

class CountryManager(models.Manager):
    def upload_flag_image_to(self, instance, filename):
        return f"""bookstore_project_setting_media/images/country_flags/{instance.country_name}-{filename}""" 
    

class Country(models.Model):
    
    objects = CountryManager()
    
    country_numeric_code = models.CharField(max_length=3, blank=False, null=False, verbose_name=_("country numeric code"), help_text= _("Entre the country numeric Code"), unique=True, primary_key=True)
    country_name = models.CharField(max_length=300, blank=False, null=False, verbose_name=_("Country"), help_text=_("Enter the country name"))
    country_phone_code = models.CharField(max_length=20, blank=False, null=False, verbose_name= _("Country phone code"), help_text= _("Enter the phone code of the country"), unique=True)
    country_abbreviation = models.CharField(max_length=3, blank=False,  null=False, verbose_name= _("Country iso code"), help_text= _("Enter country iso code"),unique=True)
    country_location_link = models.URLField(max_length=3000, blank=False, null=False, verbose_name= _("Country Location"), help_text= _("Enter the country location link"))
    country_flag = models.ImageField(upload_to=objects.upload_flag_image_to, blank=False, null=True, verbose_name=_("Country flag image"), help_text=_("Upload the country flag image"))
    # form translation
    i18n = TranslationField(fields=("country_name",))
    
    class Meta:
        verbose_name = _("Countries") # For add button in the admin panel
        verbose_name_plural = _("Countries") # For the model name on left side admin panel
        
        
    def __str__(self):
        try:
            return self.i18n[f"country_name_{get_language()}"]
        except:
            return self.i18n["country_name_en"]
        
        
    
    def clean(self, *args, **kwargs):
        if len(self.country_name) < 3:
            raise ValidationError({
                "country_name": _("The country name must be greater than 3 letters")
            })
        if len(self.country_abbreviation) != 3:
            raise ValidationError({
                "country_abbreviation": _("The country iso must be 3 letters")
            })
        super(Country, self).clean(*args, **kwargs)
    
    def save(self, *args, **kwargs):
        self.country_abbreviation = self.country_abbreviation.upper()
        self.country_name = self.country_name.capitalize()
        
        super(Country, self).save(*args, **kwargs)

class AdminAreaType(models.Model):
    #aat = admin_area_type
    aat_id = models.UUIDField(primary_key=True, null=False, editable=False, default=uuid.uuid4)
    aat_name = models.CharField(max_length=128, blank=False, null=False, verbose_name=_("Admin Area Type Name"), help_text=_("Enter the admin area type name"))
    # aat_code = models.CharField(max_length=8, blank=False, null=False, verbose_name=_("Admin Area Type Code"), help_text=_("Enter the admin area type code"))
    aat_description = models.TextField(blank=True, null=True, verbose_name=_("Admin Area Type Description"), help_text=_("Enter a description text if necessary"))
    aat_level = models.PositiveIntegerField(blank=False, null=False, verbose_name=_("Admin Area Type Level"), help_text=_("Enter the admin area type level"), validators=[MaxValueValidator(4), MinValueValidator(1)])
    i18n = TranslationField(fields=["aat_name", "aat_description"], blank=False, null=False)
    
    def translated_name(self):
        try:
            return self.i18n[f"aat_name_{get_language()}"]
        except:
            return self.aat_name
        
    def translated_description(self):
        try:
            return self.i18n[f"aat_description_{get_language()}"]
        except:
            return self.aat_description
        
    def __str__(self):
        try:
            return  self.i18n[f"aat_name_{get_language()}"]
        except:
            return  self.aat_name
        
   
        
class AdminArea(models.Model):
    """
    aa ==> AdminArea
    This db class will be used in the process of saving i18n addresses
    
    Admin Area in comes in the second place after country
    
    Also it has relation with another db class called AdminAreaTypes, because the admin area could be of different types
    Ex: State, Governorate, etc..
    
    In this class the translation field will be the aa_name, aa_local_name and aa_description
    """
    # aa --> admin_area
    aa_id = models.UUIDField(primary_key=True, null=False, editable=False, default=uuid.uuid4)
    country = models.ForeignKey(Country,  null=False, blank=False, verbose_name=_("Country"), help_text= _("Select country for that admin area"), on_delete=models.CASCADE, related_name="country_admin_area")
    aa_type = models.ForeignKey(AdminAreaType, null=True, blank=False, verbose_name=_("Admin area type"), help_text=_("Select a type for that admin area"), on_delete=models.SET_NULL, validators=[ValidateAALevelMustBe(level_must_be=1)])
    aa_code = models.CharField(max_length=50, verbose_name=_("ISO code"), help_text=_("Enter the ISO code for that admin area"), blank=False, null=False, unique=True)
    aa_name = models.CharField(max_length=255, verbose_name=_("Name"), help_text=_("Enter the admin area name"), blank=False, null=False)
    aa_local_name = models.CharField(max_length=255, verbose_name=_("Local name"), help_text=_("Enter the admin area local name if exists"), blank=True, null=True)
    aa_description = models.TextField(max_length=10000, verbose_name=_("Description"), help_text=_("Enter a description text if necessary"), blank=True, null=True)

    i18n = TranslationField(fields=["aa_name", "aa_local_name", "aa_description"], blank=True, null=True)
    
    
    def __str__(self):
        try:
            return self.i18n[f"aa_name_{get_language()}"]
        except:
            return self.aa_name
        
    def translated_name(self):
        try:
            return self.i18n[f"aa_name_{get_language()}"]
        except:
            return self.aat_name
        
    def translated_description(self):
        try:
            return self.i18n[f"aa_description_{get_language()}"]
        except:
            return self.aa_description
        
    def translated_local_name(self):
        try:
            return self.i18n[f"aa_local_name{get_language()}"]
        except:
            return self.aa_local_name
        
    def get_translate_fields(self):
        return self.i18n.get_translated_fields()

    
    @staticmethod
    def return_model_cache_key():
        return "aa_objects_dict"
    

class SubAdminArea(models.Model):
    """
    saa ==>
    CREATE TABLE sub_admin_areas (
    id SERIAL PRIMARY KEY,
    admin_area_id INT NOT NULL REFERENCES admin_areas(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    local_name VARCHAR(255)
    );
    """
    saa_id = models.UUIDField(primary_key=True, editable=False, default=uuid.uuid4)
    saa_code = models.CharField(max_length=10, verbose_name=_("ISO code"), help_text=_("Enter the sub admin area iso code"), blank=False, null=False, unique=True)
    s_aat = models.ForeignKey(AdminAreaType, null=True, blank=False, verbose_name=_("Admin area type"), help_text=_("Select a type for that admin area"), on_delete=models.SET_NULL, validators=[ValidateAALevelMustBe(level_must_be=1)])
    saa_aa = models.ForeignKey(AdminArea, null=False, blank=False, verbose_name=_("Admin area"), help_text=_("Select the admin area that this sub is belong to"), on_delete=models.CASCADE)
    saa_name = models.CharField(max_length=255, verbose_name=_("Name"), help_text=_("Enter the sub admin area name"), blank=False, null=False)
    saa_local_name = models.CharField(max_length=255, verbose_name=_("Local name"), help_text=_("Enter the local name of this sub admin area if exists"), blank=True, null=True)
    saa_description = models.TextField(max_length=10000, verbose_name=("Description"), help_text=_("Enter a description text if necessary"), blank=True, null=True)
    
    i18n = TranslationField(fields=["saa_name", "saa_local_name", "saa_description"], blank=True, null=True)
    
    def __str__(self):
        try:
            return self.i18n[f"saa_name_{get_language()}"]
        except:
            return self.saa_name
        
    def translated_name(self):
        try:
            return self.i18n[f"saa_name_{get_language()}"]
        except:
            return self.saa_name
        
    def translated_description(self):
        try:
            return self.i18n[f"saa_description_{get_language()}"]
        except:
            return self.saa_description
        
    def translated_local_name(self):
        try:
            return self.i18n[f"saa_local_name{get_language()}"]
        except:
            return self.saa_local_name
        
    def get_translate_fields(self):
        return self.i18n.get_translated_fields()

    
    @staticmethod
    def return_model_cache_key():
        return "saa_objects_dict"
    
class Localities(models.Model):
    """
    l => locality
    """
    
    l_id = models.UUIDField(primary_key=True, editable=False, default=uuid.uuid4)
    l_code = models.CharField(max_length=50, verbose_name=_("Locality code"), help_text=_("Enter the locality code"), blank=False, null=False, unique=True)
    # saa => sub admin area
    l_saa = models.ForeignKey(SubAdminArea, blank=True, null=True, verbose_name=_("Sub admin area"), help_text=_("Select the sub admin area for this locality"), on_delete=models.CASCADE)
    # aa => admin area
    l_aa = models.ForeignKey(AdminArea, blank=True, null=True, verbose_name=_("Admin area"), help_text=_("Select admin area for this locality"), on_delete=models.CASCADE)
    # aat => admin admin area type (locality type)
    l_aat = models.ForeignKey(AdminAreaType, blank=False, null=True, verbose_name=_("Locality type"), help_text=_("Select the type of this locality"), on_delete=models.SET_NULL, validators=[ValidateAALevelMustBe(level_must_be=3)])
    l_name = models.CharField(max_length=255, blank=False, null=False, verbose_name=_("Name"), help_text=_("Enter the name of this locality"))
    l_local_name = models.CharField(max_length=255, blank=True, null=True, verbose_name=_("Local name"), help_text=_("Enter the local name"))
    l_description = models.TextField(max_length=10000, verbose_name=_("Description"), help_text=_("Enter a description text if necessary"), blank=True, null=True)
    
    i18n = TranslationField(fields=["l_name", "l_local_name", "l_description"], blank=True, null=True)
    
    def __str__(self):
        try:
            return self.i18n[f"l_name_{get_language()}"]
        except:
            return self.l_name
        
    def clean(self):
        """
        This function i will use for validating the fields
        In specific the l_aa and l_saa, the validator will validate that those both fields at least one of them is not null
        """
        if self.l_aa is None and self.l_saa is None:
            raise ValidationError({
                "l_aa": _("Both fields sub admin area and admin area, have null values. At least on of the two field must be not null"),
                "l_saa": _("Both fields sub admin area and admin area, have null values. At least on of the two field must be not null")
            })
        return super().clean()
        
    def save(self, *args, **kwargs):
        
        self.full_clean()
        return super().save(*args, **kwargs)
        
    def translated_name(self):
        try:
            return self.i18n[f"l_name_{get_language()}"]
        except:
            return self.l_name
        
    def translated_description(self):
        try:
            return self.i18n[f"l_description_{get_language()}"]
        except:
            return self.l_description
        
    def translated_local_name(self):
        try:
            return self.i18n[f"l_local_name{get_language()}"]
        except:
            return self.l_local_name
        
    def get_translate_fields(self):
        return self.i18n.get_translated_fields()

    
    @staticmethod
    def return_model_cache_key():
        return "l_objects_dict"
    
class SubLocalities(models.Model):
    """
    sl => sub locality/ies


    """
    
    sl_id = models.UUIDField(primary_key=True, editable=False, default=uuid.uuid4)
    sl_code = models.CharField(max_length=50, verbose_name=_("Sub locality code"), help_text=_("Enter sub locality code"), blank=False, null=False)
    # l => locality
    sl_l = models.ForeignKey(Localities, blank=False, null=False, verbose_name=("Locality"), help_text=_("Select the locality to which this sub locality is belong"), on_delete=models.CASCADE)
    sl_aat = models.ForeignKey(AdminAreaType, blank=False, null=True, verbose_name=("Sub locality type"), help_text=_("Select a type of this sub locality"), on_delete=models.SET_NULL, validators=[ValidateAALevelMustBe(level_must_be=4)])
    sl_name = models.CharField(max_length=255, verbose_name=_("Name"), help_text=_("Enter the sub locality name"), blank=False, null=False)
    sl_local_name = models.CharField(max_length=255, verbose_name=_("Local name"), help_text=_("Enter the local name of this sub locality if exists"), blank=True, null=True)
    sl_description = models.TextField(max_length=10000, verbose_name=_("Description"), help_text=_("Enter a description text if necessary"), blank=True, null=True)
    
    i18n = TranslationField(fields=["sl_name", "sl_local_name", "sl_description"], blank=True, null=True)
    
    def __str__(self):
        try:
            return self.i18n[f"sl_name_{get_language()}"]
        except:
            return self.sl_name
    
    def translated_name(self):
        try:
            return self.i18n[f"sl_name_{get_language()}"]
        except:
            return self.sl_name
        
    def translated_description(self):
        try:
            return self.i18n[f"sl_description_{get_language()}"]
        except:
            return self.sl_description
        
    def translated_local_name(self):
        try:
            return self.i18n[f"sl_local_name{get_language()}"]
        except:
            return self.sl_local_name
        
    def get_translate_fields(self):
        return self.i18n.get_translated_fields()

    
    @staticmethod
    def return_model_cache_key():
        return "sl_objects_dict"
    

#This class must be in the Users app

class AddressesStandard(models.Model):
    """
    as = addresses standard
    CREATE TABLE addresses (
    id BIGSERIAL PRIMARY KEY,    -- or UUID v7 if distributed

    recipient_name VARCHAR(255),
    organization   VARCHAR(255),

    address_line1  VARCHAR(255) NOT NULL,
    address_line2  VARCHAR(255),
    address_line3  VARCHAR(255),

    country_id     INT NOT NULL REFERENCES countries(id),
    admin_area_id  INT REFERENCES admin_areas(id),
    sub_admin_area_id INT REFERENCES sub_admin_areas(id),
    locality_id    INT REFERENCES localities(id),
    sublocality_id INT REFERENCES sublocalities(id),

    postal_code    VARCHAR(50),
    sorting_code   VARCHAR(50),

    latitude       DECIMAL(9,6),
    longitude      DECIMAL(9,6),

    full_address   TEXT,
    ) ;
    """
    
    id = models.UUIDField(primary_key=True, editable=False, default=uuid.uuid4)
    recipient_name = models.CharField(max_length=255, verbose_name=_("Recipient name"), help_text=_("Enter the recipient name, the name of the person that this address belong to him"), blank=True, null=True)
    organization = models.CharField(max_length=255, verbose_name=_("Organization"), help_text=_("Enter the organization name"), blank=True, null=True)
    
    address_line_1 = models.CharField(max_length=255, blank=False, null=False, verbose_name=_("Address line 1"), help_text=_("Enter the you address line 1"))
    address_line_2 = models.CharField(max_length=255, blank=True, null=True, verbose_name=_("Address line 2"), help_text=_("Enter the you address line 2, if necessary"))
    address_line_3 = models.CharField(max_length=255, blank=True, null=True, verbose_name=_("Address line 3"), help_text=_("Enter the you address line 3, if necessary"))
    
    country = models.ForeignKey(Country, blank=False, null=False, verbose_name=_("Country"), help_text=_("Select the country to which this address is belong to"), on_delete=models.PROTECT)
    admin_area = models.ForeignKey(AdminArea, blank=True, null=True, verbose_name=_("Admin area"), help_text=_("Select the admin area"), on_delete=models.PROTECT)
    sub_admin_area = models.ForeignKey(SubAdminArea, blank=True, null=True, verbose_name=_("Sub admin area"), help_text=_("Select the sub admin area"), on_delete=models.PROTECT)
    locality = models.ForeignKey(Localities, blank=True, null=True, verbose_name=_("Locality"), help_text=_("Enter the locality"), on_delete=models.PROTECT)
    sub_locality = models.ForeignKey(SubLocalities, blank=True, null=True, verbose_name=_("Sub locality"), help_text=_("Select the sub locality"), on_delete=models.PROTECT)
    
    postal_code = models.CharField(max_length=50, verbose_name=_("Postal code"), help_text=_("Enter the postal code"), blank=True, null=True)
    sorting_code = models.CharField(max_length=50, verbose_name=_("Sorting code"), help_text=_("Enter sorting code"), blank=True, null=True)
    
    latitude = models.DecimalField(max_digits=15, null=False, editable=False)
    longitude = models.DecimalField(max_digits=15, null=False, editable=False)
    
    full_address_text = models.TextField(max_length=1024, editable=False, null=False)
    
    
    class Meta:
        abstract = True
        
    def __str__(self):
        return self.full_address_text
        
    
    
class SupportedLanguages(models.Model):
    language_code = models.SlugField(primary_key=True ,max_length=100, editable=False) # this is the primary key for this table, which is the name  of the language, but slug (hallo world->slug-> hallo-world)
    language_name = models.CharField(max_length=100, unique=True, verbose_name = _("Language name"), help_text= _("Enter the language name")) # This field store the name of the language
    country = models.ManyToManyField(Country, related_name="country_languages", verbose_name= _("Spoken in"), help_text="Select the countries that speak this language") # This field define the may to many relationship between country and this table, because a specific language could be used in different countries line English
    country_preferred_language = models.ForeignKey(Country, related_name= "country_preferred_language", blank=False, null=True, on_delete=models.CASCADE, verbose_name = _("Main language for"), help_text = _("Select the country in which the language is the main one")) # this field is important to specify the main language of the country so when the usee select the country, automatically the country main language will be selected
    
    # display the a string for the table instance
    i18n = TranslationField(fields=("language_name",))
    def __str__(self):
        # return the language name in current language activate if exists otherwise will return the default language which is english
        if self.i18n is not None and self.i18n != {}:
            try:
                return self.i18n[f"language_name_{get_language()}"]
            except:
                return self.language_name
        else:
            return self.language_name
        
    def clean(self):
        if len(self.language_name) < 3:
            raise ValidationError(
                {"language_name": _("The language name must be at least 3 characters characters"),}
            )
        try:
            self.language_code = Lang(self.language_name.capitalize()).pt1
        except:
            raise ValidationError(
                {"language_name": _("Invalid language name. This language %(language_name)s is not exists in ISO") % {'language_name': self.language_name}},
            )
        return super().clean()
    
    # slug the name of the language and pass it to the language_code pk
    def save(self, *args, **kwargs):
        try:
            if self.language_code == "":
                self.language_code = Lang(self.language_name.capitalize()).pt1     
        except:
            pass
        return super(SupportedLanguages, self).save(args, kwargs)
        
        
        

class Governorate(models.Model):
    governorate_id = models.UUIDField(default=uuid.uuid1, primary_key=True, editable=False)
    country = models.ForeignKey(Country, null=False, blank=False, verbose_name=_("Country"), help_text=_("Select the country"), on_delete=models.PROTECT, related_name="country_governorate")
    governorate_abbreviation = models.CharField(max_length=50, unique=True, blank=False, null=False, verbose_name=_("Enter the governorate abbreviation"), help_text=_("Enter the governorate abbreviation"))
    governorate_name = models.CharField(max_length=255, null=False, blank=False, verbose_name=_("Governorate name"), help_text=_("Enter the governorate name"))
    governorate_phone_code = models.CharField(max_length=10, null=False, blank=False , verbose_name=_("Governorate phone code"), help_text=_("Enter the governorate phone code"))
    governorate_location_link = models.URLField(max_length=3000, null=False, blank=False, verbose_name=_("Governorate location"), help_text=_("Enter the governorate location link"))
    
    class Meta:
        verbose_name = _("Governorates") # For add button in the admin panel
        verbose_name_plural = _("Governorates") # For the model name on left side admin panel
        
        
    def __str__(self):
        return _("Governorate:") + _(self.governorate_name)
    
    def clean(self, *args, **kwargs):
        if len(self.governorate_name) < 3:
            raise ValidationError({
                "governorate_name":_("The governorate name must be greater than 3 letters")
            })
        if len(self.governorate_abbreviation) < 2: 
            raise ValidationError({
                "governorate_abbreviation":_("The governorate abbreviation must be greater than 2 letters")
            })
        super(Governorate, self).clean(*args, **kwargs)
        
    def save(self, *args, **kwargs):
        # if its created
        if self.governorate_abbreviation.split("-").__len__() > 1:
            # here is updated
            if self.governorate_abbreviation.split("-")[0].upper() != self.country.country_abbreviation.upper():
                take_old_country_abbreviation = self.governorate_abbreviation.split("-")[0].upper()
                self.governorate_abbreviation = self.governorate_abbreviation.replace(f"{take_old_country_abbreviation}",f"{self.country.country_abbreviation}")
                del take_old_country_abbreviation
        else:
            self.governorate_abbreviation = (self.country.country_abbreviation + "-" + self.governorate_abbreviation).upper()
            
        self.governorate_abbreviation = self.governorate_abbreviation.upper()
        self.governorate_name = self.governorate_name.capitalize()
        super(Governorate, self).save(*args, **kwargs)
        
        
        
class Cites(models.Model):
    city_id = models.UUIDField(default=uuid.uuid1, primary_key=True, editable=False)
    governorate = models.ForeignKey(Governorate, null=False, blank=False, verbose_name=_("Governorate"), help_text=_("Select the Governorate"), on_delete=models.PROTECT, related_name="city_governorate")
    city_abbreviation = models.CharField(max_length=50, unique=True, blank=False, null=False, verbose_name=_("Enter the city abbreviation"), help_text=_("Enter the city abbreviation"))
    city_name = models.CharField(max_length=255, null=False, blank=False, verbose_name=_("City name"), help_text=_("Enter the city name"))
    city_location_link = models.URLField(max_length=3000, null=False, blank=False, verbose_name=_("City location"), help_text=_("Enter the city location link"))
    postal_code = models.CharField(max_length=50, blank=False, null=False, verbose_name=_("City postal code"), help_text=_("please entre the city postal code"), unique=True)
    
    class Meta:
        verbose_name = _("Cites") # For add button in the admin panel
        verbose_name_plural = _("Cites") # For the model name on left side admin panel
        
        
    def __str__(self):
        return _("City:") + _(self.city_name)
    
    def clean(self, *args, **kwargs):
        if len(self.city_name) < 3:
            raise ValidationError({
                "city_name":_("The city name must be greater than 3 letters")
            })
        if len(self.city_abbreviation) < 2: 
            raise ValidationError({
                "city_abbreviation":_("The city abbreviation must be greater than 2 letters")
            })
        super(Cites, self).clean(*args, **kwargs)
        
    def save(self, *args, **kwargs):
        if self.city_abbreviation.split("-").__len__() > 1:
            if self.city_abbreviation.split("-")[0] != self.governorate.country.country_abbreviation or self.city_abbreviation.split("-")[1] != self.governorate.governorate_abbreviation.split("-")[1]:
                # if only the country_abbreviation  is being changed
                if self.city_abbreviation.split("-")[0] != self.governorate.country.country_abbreviation:
                    take_old_country_abbreviation = self.city_abbreviation.split("-")[0]
                    self.city_abbreviation = self.city_abbreviation.replace(f"{take_old_country_abbreviation}",f"{self.governorate.country.country_abbreviation}")
                    del take_old_country_abbreviation
                # if only the governorate_abbreviation  is being changed
                if self.city_abbreviation.split("-")[1] != self.governorate.governorate_abbreviation.split("-")[1]:
                    take_old_governorate_abbreviation = self.city_abbreviation.split("-")[1]
                    self.city_abbreviation = self.city_abbreviation.replace(f"{take_old_governorate_abbreviation}",f"{self.governorate.governorate_abbreviation}")
                    del take_old_governorate_abbreviation
        else:
            self.city_abbreviation = (self.governorate.governorate_abbreviation + "-" + self.city_abbreviation).upper()
        self.city_name = self.city_name.capitalize()
        super(Cites, self).save(*args, **kwargs)
   
   
class UserBenefits(models.Model):
    # ub = User Benefits
    ub_id = models.UUIDField(primary_key=True, null=False, editable=False, default=uuid.uuid4)
    ub_name = models.CharField(max_length=255, null=False, blank=False, verbose_name=_("Benefits name"), help_text=_("Enter the benefit name"))
    ub_description = models.TextField(max_length=10000, null=False, blank=False, default=_("This Benefits is..."), verbose_name=_("Benefit description"), help_text=_("Please describe this benefit"))
    
    def __str__(self):
        return _("User benefit: ") + _(self.ub_name)
         
class TypeOfUsers(models.Model):
    # tou = Type of Users
    # ub = User Benefits
    tou_id = models.UUIDField(primary_key=True, null=False, editable=False, default=uuid.uuid4)
    tou_name = models.CharField(max_length=255, null=False, blank=False, verbose_name=_("Type name"), help_text=_("Enter the name of the type of user"))
    ub = models.ManyToManyField(UserBenefits, verbose_name=_("Benefits"), help_text=_("Select the benefits that this type of user will have"))
    tou_description = models.TextField(max_length=10000, null=False, blank=False, verbose_name=_("Type Description"), help_text=_("Describe this user type can do what"), default=_("This type of user can do..."))
    
    def __str__(self):
        return _("Type of user:") + _(self.tou_name)
    
    
class WebsitePagesName(models.Model):
    # WPN, Website Pages Name
    wpn_id = models.UUIDField(primary_key=True, null=False, editable=False, default=uuid.uuid1)
    wpn_name = models.CharField(max_length=255, blank=False, null=False, unique=True, verbose_name=_("Web page name"), help_text=_("Enter the web page name.\nIt mus be unique name"))
    wpn_description = models.TextField(max_length=10000, blank=False, null=False, verbose_name=_("Web page description"), help_text=_("Describe this web page"), default=_("This web page is...."))
    
    def __str__(self):
        return _("WPN(Website Page Name) | ") + _(self.wpn_name)
    
    
    def save(self, *args, **kwargs):
        self.wpn_name = re.sub('\s+', '_', self.wpn_name)
        super(WebsitePagesName, self).save(args, kwargs)
    
    
class Policy(models.Model):
    # p = Policy
    p_id = models.UUIDField(primary_key=True, editable=False, null=False, default=uuid.uuid1)
    p_title = models.CharField(max_length=255, blank=False, null=False, verbose_name=_("Policy title"), help_text=_("Enter the policy title"))
    p_body = models.TextField(max_length=10000, blank=False, null=False, verbose_name=_("Policy"), help_text=_("Enter the policy"), default=_("This policy is..."))
    
    
    i18n = TranslationField(fields=["p_body","p_title"])
    
    def __str__(self):
        return _("Policy: ") + _(self.p_title)
    
class DefaultTextInWebpageManager(models.Manager):
    def upload_illustration_image_to(self, instance, filename):
        return f"""bookstore_project_setting_media/images/default_text_in_webpage/{instance.wpn.wpn_name}/{filename}"""

    
# This table store the text that we want to review to the user 
class DefaultTextInWebpage(models.Model):
    # DTW: Default Text in Webpage
    dtw_id = models.UUIDField(primary_key=True, editable=False, null=False, default=uuid.uuid1)
    objects = DefaultTextInWebpageManager()
    wpn = models.ForeignKey(WebsitePagesName, null=False, blank=False, verbose_name=
                            "Web page name", help_text="Select the web page that this text is belong", on_delete=models.DO_NOTHING, related_name="wpn_ttw")
    dtw_title = models.CharField(max_length=255, blank=False, null=False, verbose_name=_("Text title"), help_text=_("Write the text title. It must be in english"))
    dtw_description = models.TextField(max_length=2000, blank=False, null=False, verbose_name=_("Text Description"), help_text=_("Describe this text"), default=_("This text is..."))
    dtw_illustration_image = models.FileField(max_length=4096,verbose_name=_("Illustrations Image"), help_text=_("Upload an illustration image of the position of the text in the webpage"),blank=False, null=False, upload_to=objects.upload_illustration_image_to, validators=[FileExtensionValidator(['png'])])
    dtw_text = models.CharField(max_length=255, verbose_name=_("Default Webpage Text"), blank=False, null=False, help_text=_("Enter the text"))
    
    i18n = TranslationField(fields=["dtw_description", "dtw_text"], blank=False, null=False)
    
    class Meta:
        verbose_name = _("Default Text in Webpage")
        verbose_name_plural = _("Default Texts in Webpages")
        ordering = ["dtw_title",]
    # create a tag 
    def image_tag(self):
        if self.dtw_illustration_image != "":
            return format_html(f"""
                            <div class="image-to-zoom" style="--url: url({self.dtw_illustration_image.url}); --zoom-x: 0%; --zoom-y: 0%; --display: none; --zoom-percentage: 200%;">
                                    <p style="--display-p:none;">{_("The  dropped image will be displayed here")}</p>
                                    <img src="{self.dtw_illustration_image.url}" style="--display-img:block"/>
                                </div>
                            """)
        else:
            return format_html(f"""
                            <div class="image-to-zoom" style="--url: url(); --zoom-x: 0%; --zoom-y: 0%; --display: none; --zoom-percentage: 200%;">
                                    <p style="--display-p:block;">{_("The  dropped image will be displayed here")}</p>
                                    <img src="" style="--display-img:none"/>
                                </div>
                            """)
    
    def translated_description(self):
        try:
            return self.i18n[f"dtw_description_{get_language()}"]
        except:
            return self.dtw_description
        
    def translated_text(self):
        try:
            return self.i18n[f"dtw_text_{get_language()}"]
        except:
            return self.dtw_text
    
    image_tag.short_description = _('Display image')
    image_tag.allow_tags = True
    
    def __str__(self):
        
        try:
            return self.i18n[f"dtw_text_{get_language()}"]
        except:
            return self.dtw_text
    
    def save(self, *args, **kwargs):
        # replace the white spaces with "_"
        self.dtw_title = re.sub('\s+', '_', self.dtw_title)
        super(DefaultTextInWebpage, self).save(args, kwargs)
        

    
class LastStavedJSON(models.Model):
    # LSJ, Last Staved JSON
    lsj_id = models.UUIDField(primary_key=True, null=False, editable=False, default=uuid.uuid1)
    lsj_data = models.JSONField()
    
    
    def has_add_permission(self):
        if LastStavedJSON.objects.all().count() > 1:
            return False
        else:
            return True



class WebSiteImages(models.Model):
    # WSI, WebSite Images
    wsi_id = models.UUIDField(primary_key=True, null=False, editable=False, default=uuid.uuid1)
    wpn = models.ForeignKey(WebsitePagesName, blank=False, null=False, related_name="wpn_wsi", on_delete=models.CASCADE)
    wsi_image_name = models.CharField(max_length=255,  null=False, blank=False, verbose_name="Image name", help_text="Enter the image name")
    wsi_description = models.TextField(max_length=10000, blank=False, null=False, verbose_name="Web image description", help_text="Describe this web image", default="This web image is...")
    wsi_image = models.ImageField(verbose_name="Web image", blank=False, null=False, validators=[validate_image_extensions,], upload_to=upload_website_image_to)
    
    
    def __str__(self):
        return _("WSI(Website Image) | ") + _(self.wsi_image_name)
    
    
      
        
# DB signals
# Pre save signals
# Pre save signal for country, to change the abbreviation in its child table
@receiver(pre_save, sender=Country)
def update_governorate_cites_abbreviation_on_save(sender, instance,**kwargs):
    # if the you want to update the country table
    if not instance._state.adding:
        # retrieve the instance, going to be saved, form the model using instance pk
        get_on_saving_instance = Country.objects.get(pk=instance.pk)
        # check if the instance is updated
        if get_on_saving_instance.country_abbreviation != instance.country_abbreviation:
            # Gets all the governorate related with the country instance
            get_all_governorate_related_with_country = Governorate.objects.filter(country = instance)
            # loop to update all governorate_abbreviation related with this country instance
            for governorate in get_all_governorate_related_with_country:
                updated_governorate_abbreviation = governorate.governorate_abbreviation.replace(f"{get_on_saving_instance.country_abbreviation}",f"{instance.country_abbreviation}")
                get_all_governorate_related_with_country.filter(pk=governorate.pk).update(governorate_abbreviation=updated_governorate_abbreviation)
                del updated_governorate_abbreviation
                
            del get_all_governorate_related_with_country, get_on_saving_instance
        else:
            del get_on_saving_instance

# update the cache when the before SupportedLanguages changes
@receiver(pre_save, sender=SupportedLanguages)
def update_the_cache_when_the_supported_languages_added_updated(sender, instance,**kwargs):
    # if the cache dose not have  supported_language_dictionary
    if cache.get("supported_language_dictionary") is None:
        get_all_supported_language = SupportedLanguages.objects.all()
        supported_language_dictionary = {}
        supported_language_tuple = []
        for lang in get_all_supported_language:
            supported_language_dictionary[lang.language_code[0:2]] = lang
            supported_language_tuple.append((f"{lang.language_code[0:2]}", _(lang.language_name)))
            new_dir_path = os.path.join(settings.BASE_DIR, f"locale/{lang.language_code[0:2]}")
            if not os.path.exists(new_dir_path):
                os.makedirs(new_dir_path)
        cache.set("supported_language_dictionary", supported_language_dictionary, timeout=None)
        settings.LANGUAGES = tuple(supported_language_tuple)
        
    else:
        # get supported_language_dictionary from cache
        get_supported_language_dictionary = cache.get("supported_language_dictionary")
        # update the supported_language_dictionary by adding the new language
        get_supported_language_dictionary[instance.language_code[0:2]] = instance
        # update the cache
        cache.set("supported_language_dictionary", get_supported_language_dictionary, timeout=None)
        # configure the django project to update this language
        # first get the existing languages from the configuration
        get_language_tuple_from_conf = settings.LANGUAGES
        # Casting it to list, so we can append new language 
        get_language_tuple_from_conf = list(get_language_tuple_from_conf)
        # get the language to be modified
        get_previous_language = SupportedLanguages.objects.filter(pk=instance.pk)
        # remove the previous language from that list
        if get_previous_language.exists():
            get_language_tuple_from_conf.remove((f"{get_previous_language[0].language_code[0:2]}", _(get_previous_language[0].language_name)))
            # Add the updated language to that list
            get_language_tuple_from_conf.append((f"{instance.language_code[0:2]}", _(instance.language_name)))
            # Casting it back to tuple and then pass it the the LANGUAGES configuration
            settings.LANGUAGES = tuple(get_language_tuple_from_conf)
            
@receiver(post_save, sender=SupportedLanguages)
def add_new_language(sender, instance, created,**kwargs):
    if created:
        # get supported_language_dictionary from cache
        get_supported_language_dictionary = cache.get("supported_language_dictionary")
        # update the supported_language_dictionary by adding the new language
        get_supported_language_dictionary[instance.language_code[0:2]] = instance
        # update the cache
        cache.set("supported_language_dictionary", get_supported_language_dictionary, timeout=None)
        # configure the django project to add this language
        # first get the existing languages from the configuration
        get_language_tuple_from_conf = settings.LANGUAGES
        # Casting it to list, so we can append new language 
        get_language_tuple_from_conf = list(get_language_tuple_from_conf)
        # Add the new language to that list
        get_language_tuple_from_conf.append((f"{instance.language_code.lower()[0:2]}", _(instance.language_name)))
        # Create new dir for that new language
        new_dir_path = os.path.join(settings.BASE_DIR, f"locale/{instance.language_code[0:2]}")
        # check if the dir is not exists
        if not os.path.exists(new_dir_path):
            os.makedirs(new_dir_path)
        # Casting it back to tuple and then pass it the the LANGUAGES configuration
        settings.LANGUAGES = tuple(get_language_tuple_from_conf)
        # run this command to create the django po file
        # update the language json file
        create_get_update_delete_language_from_json_file(update=True, language_key=instance.language_code[0:2], language_name=instance.language_name)
        subprocess.run(f"py manage.py makemessages -l {instance.language_code[0:2]}")
        # subprocess.run("py manage.py compilemessages")
        
            
# pre_delete signal
@receiver(pre_delete, sender=SupportedLanguages)
def update_project_setting_when_language_deleted(sender, instance, **kwargs):
    # remove that language form supported languages dictionary
    # get all languages inside the supported_language_dictionary in the cache
    get_all_languages_from_supported_language_dictionary = cache.get("supported_language_dictionary")
    
    # check if the cache is not empty
    if get_all_languages_from_supported_language_dictionary is not None:
        try:
            # remove the language from the dictionary
            get_all_languages_from_supported_language_dictionary.pop(f"{instance.language_code[0:2]}")
        except:
            pass
        finally:   
            # update the cache
            cache.set("supported_language_dictionary", get_all_languages_from_supported_language_dictionary, timeout=None)
        # update also the language project configuration
        # getting all languages form languages configuration
        get_languages_conf = list(settings.LANGUAGES)
        # remove that language
        try:
            get_languages_conf.remove((f"{instance.language_code[0:2]}", _(instance.language_name)))
        except:
            pass
        finally:
            # update the languages configurations
                settings.LANGUAGES = tuple(get_languages_conf)
                create_get_update_delete_language_from_json_file(delete=True, language_key=instance.language_code[0:2], language_name=instance.language_name)
                

@receiver(pre_delete, sender=Country)
def update_languages(sender, instance, **kwargs):
    # remove country form cache
    get_countries_from_cache = cache.get("supported_countries")
    if get_countries_from_cache is not None:
        get_countries_from_cache.remove(instance)
        cache.set("supported_countries", get_countries_from_cache, timeout=None)
        del get_countries_from_cache
        
        
        

        
# Post ave signals          
@receiver(post_save, sender=Country)
def update_governorate_abbreviation_after_saving_country(sender, instance,created,**kwargs):
    # get all governorate related with the updated country instance
    get_all_governorate_related_with_country = Governorate.objects.filter(country = instance)
    # loop to update all governorate_abbreviation related with this country instance
    for governorate in get_all_governorate_related_with_country:
        governorate.save()
    if created:
        get_language = SupportedLanguages.objects.get(pk="english")
        get_language.country.add(instance)
        get_language.save()
        # update cache 
        get_cache_counties = cache.get("supported_countries")
        if get_cache_counties is not None:
            get_cache_counties.append(instance)
            cache.set("supported_countries", get_cache_counties, timeout=None)
        
    # update the translation system (django.po files)

    
        
        
@receiver(post_save, sender=Governorate)
def update_cites_abbreviation_after_governorate_being_updated(sender, instance,**kwargs):
    # get all cites related with the updated governorate instance
    get_all_cites_related_with_governorate = Cites.objects.filter(governorate = instance)
    # loop to update all cites_abbreviation related with this governorate instance
    for city in get_all_cites_related_with_governorate:
        city.save()
        
        
@receiver(post_save, sender=DefaultTextInWebpage)
def update_cache_on_update_or_add_default_text_in_webpage(sender, instance,**kwargs):
    get_text_to_update = cache.get(f"{instance.wpn.wpn_name}_text")
    if get_text_to_update is not None:
        get_text_to_update[instance.dtw_title] = instance
        cache.set(f"{instance.wpn.wpn_name}_text", get_text_to_update, timeout=None)
    else:
        get_text_to_update = {
            f"{instance.dtw_title}": instance
        }
        cache.set(f"{instance.wpn.wpn_name}_text", get_text_to_update, timeout=None)
        
        
        
@receiver(post_save, sender=WebSiteImages)
def update_cache_on_update_or_add_website_images(sender, instance, **kwargs):
    get_images_to_update = cache.get(f"{instance.wpn.wpn_name}_img")
    if get_images_to_update is not None:
        get_images_to_update[instance.wsi_image_name] = instance
        cache.set(f"{instance.wpn.wpn_name}_img", get_images_to_update, timeout=None)
        

                
        

        
        

 

        
            
        
        
        

        
    
    
