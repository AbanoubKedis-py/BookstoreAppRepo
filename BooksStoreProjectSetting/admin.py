import os
from collections.abc import Callable, Sequence
from typing import Any
from django.contrib import admin
from django.contrib.admin import ModelAdmin
from django.contrib import messages
from django.db.models.fields import Field
from django.db.models.query import QuerySet
from django.forms import ModelForm
from django.forms.fields import TypedChoiceField
from django.conf import settings
from django.http import HttpRequest
from django.http.response import HttpResponse
from django.http import HttpResponseRedirect
from django.core.cache import cache
from django.utils.translation import gettext_lazy as _
from .models import Country,Governorate,Cites, Policy, DefaultTextInWebpage, LastStavedJSON, WebSiteImages, WebsitePagesName, SupportedLanguages
from .language_json_method import create_get_update_delete_language_from_json_file
from .admin_supplement import return_translations_fields_to_fieldsets
from .forms import DefaultTextInWebpageForm, WebSiteImagesFrom




# Register your models here.

class ModelAdminDeletePermissionNo(ModelAdmin):
    
    def has_delete_permission(self, request, obj=None):
        return False
    
class WebsitePagesNameAdmin(ModelAdmin):
    search_fields = ["wpn_name"]
    
    def get_readonly_fields(self, request, obj=None):
        if obj:
            return (super().get_readonly_fields(request, obj) + ("wpn_name",))
        else:
            return super().get_readonly_fields(request, obj)
    
    def has_delete_permission(self, request, obj=None):
        return False
    
    
class DefaultTextInWebpageAdmin(ModelAdmin):
    class Media:
        css = {
            "all": ["css/admin_css/image_tag.css", "css/admin_css/file_input_tag.css"],
        }
        js = ("js/default_text_in_webpage_model.js","js/admin_js/image-zoom-effect.js","js/admin_js/file_input_tag.js")
    fieldsets = (
        (_("Main fields"),
         {
             "fields":  ["wpn", "dtw_title", "dtw_description","image_tag","dtw_illustration_image", "dtw_text"],
             "description": _("Those are the main fields for this database table"),
             "classes": ["wide"],
         }
        ),
    )
    search_fields = ("dtw_title", "dtw_text","wpn__wpn_name")
    form = DefaultTextInWebpageForm
    readonly_fields = ('image_tag',)
    # filter_horizontal = ("wpn",)
    list_filter = ["wpn",]
    list_display = ["dtw_title","wpn",]
    
    
    
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs
    
    def add_view(self, request, form_url="", extra_context = None):
        # read_only_fields_list = list(self.readonly_fields)
        # for field in read_only_fields_list:
        #     if field == "dtw_title":
        #         read_only_fields_list.remove(field)
        # self.readonly_fields = tuple(read_only_fields_list)
        try:
            self.fieldsets = return_translations_fields_to_fieldsets(True, self.fieldsets, ["dtw_text","dtw_description"],_("Those are the main fields for this database table"), ["wide",])
            return super().add_view(request, form_url, extra_context)
        except:
            return super().add_view(request, form_url, extra_context)
        
    def change_view(self, request, object_id, form_url="", extra_context=None):
        try:
            # list(self.readonly_fields).index("dtw_title")
            self.fieldsets = return_translations_fields_to_fieldsets(True, self.fieldsets, ["dtw_text","dtw_description"],_("Those are the main fields for this database table"), ["wide",])
            return super().change_view(request, object_id, form_url="", extra_context=None)
        except:
            # self.readonly_fields = tuple(self.readonly_fields + ("dtw_title",))
            return super().change_view(request, object_id, form_url="", extra_context=None)
        
    def get_readonly_fields(self, request, obj=None):
        if obj:
            return (super().get_readonly_fields(request, obj) + ("dtw_title",))
        else:
            return super().get_readonly_fields(request, obj)

    
    
class WebsiteImageAdmin(ModelAdmin):
    form = WebSiteImagesFrom
    list_display = ["wsi_image_name", "wpn"]
    list_filter = ["wpn",]
    search_fields = ("wpn", "wsi_image_name",)
    
    def has_delete_permission(self, request, obj=None):
        return False
    
    def get_readonly_fields(self, request, obj=None):
        if obj:
            return  (super().get_readonly_fields(request, obj) + ("wsi_image_name",))
        else: 
            return super().get_readonly_fields(request,obj)
    
# class TextInTheWebModelAdmin(ModelAdmin):
#     form = TextInTheWebForm
#     list_filter = ["wpn",]
#     list_display = ["ttw_title", "wpn",]
    
    
#     class Media:
#         js = ('/static/js/htmx.min.js',)


#     def save_model(self, request, obj, form, change):
#         if obj is not None and not change:
#             print("here in model admin save_model change = ", change)
#             get_form_cleaned_data = form.cleaned_data
#             obj.ttw_text = {f"{get_form_cleaned_data['language']}":get_form_cleaned_data["text"]}
#         return super().save_model(request, obj, form, change)
    
    
class CountryAdmin(ModelAdmin):
    fieldsets = (
        (_("Main fields"),
            {
                "fields": ["country_numeric_code", "country_name", "country_phone_code", "country_abbreviation", "country_location_link", "country_flag"],
                "description": _("Those are the main fields for this database table"),
                "classes": ["wide"],
            },
        ),
    )
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs
    
    def add_view(self, request, form_url="", extra_context = None):
        try:
            self.fieldsets = return_translations_fields_to_fieldsets(True, self.fieldsets, ["country_name",],_("Those are the main fields for this database table"), ["wide",])
            return super().add_view(request, form_url, extra_context)
        except:
            return super().add_view(request, form_url, extra_context)
        
    def change_view(self, request, object_id, form_url="", extra_context=None):
        try:
            self.fieldsets = return_translations_fields_to_fieldsets(True, self.fieldsets, ["country_name",],_("Those are the main fields for this database table"), ["wide",])
            return super().change_view(request, object_id, form_url="", extra_context=None)
        except:
            return super().change_view(request, object_id, form_url="", extra_context=None)
        
    
    def has_delete_permission(self, request, obj=None):
        return True
    
    

        
    
    

class SupportedLanguageAdmin(ModelAdmin):
    fieldsets = (
        (
            _("Main fields"), 
            {
            "fields": ["language_name", "country", "country_preferred_language",],
            "description": _("Those are the main fields for this database table"),
            }
        ),
    )
    def get_queryset(self, request):
        """
        This function retrieves a dictionary of supported languages from a JSON file.
        If the JSON file does not exist or is empty, it creates a new dictionary by querying the SupportedLanguages model in the database.
        The created or retrieved dictionary is then saved to the JSON file for future use.

        Parameters:
        request (HttpRequest): The HTTP request object. This parameter is not used in the function's logic but is required by Django's ModelAdmin.get_queryset method.

        def get_queryset(self, request):
            # get languages from json file
            language_data = create_get_update_delete_language_from_json_file(get_data=True)
            # if languages data is None, create it from supported languages in database and save it to json file
            if language_data is None:
                language_data = {}
                for lang in SupportedLanguages.objects.all():
                    language_data[lang.language_code[0:2]] = lang.language_name
                create_get_update_delete_language_from_json_file(create=True, language_dict=language_data)
        Returns:
        dict: A dictionary containing supported languages. The keys are language codes (e.g., 'en', 'fr') and the values are language names.
        """
        qs = super().get_queryset(request)
        
        # get languages from json file
        language_data = create_get_update_delete_language_from_json_file(get_data=True)
    
        # if languages data is None or dose not have any value, create it from supported languages in database and save it to json file
        if language_data is None or language_data == {}:
            # will search for all languages in db and create json file with all languages
            language_data = {}
            # will create only that file if the database has languages 
            if qs.exists():
                for lang in qs.all():
                    language_data[lang.language_code[0:2]] = lang.language_name
                create_get_update_delete_language_from_json_file(create=True, language_dict=language_data)
            
        return qs

    def add_view(self, request, form_url='', extra_context=None):
        """
        This function overrides the add_view method in Django's ModelAdmin class.
        It checks if the number of objects in the current model exceeds 3.
        If the count is greater than 3, it displays an error message to the user and redirects them back to the previous page.
        If the count is less than or equal to 3, it calls the parent class's add_view method to proceed with adding a new object.

        Parameters:
        - request (HttpRequest): The HTTP request object.
        - form_url (str): The URL of the form to be displayed. Default value is an empty string.
        - extra_context (dict): Additional context data to be passed to the form. Default value is None.

        Returns:
        - HttpResponseRedirect: If the count of objects in the model exceeds 3, it returns an HttpResponseRedirect object to redirect the user back to the previous page.
        - HttpResponse: If the count of objects in the model is less than or equal to 3, it returns the response from the parent class's add_view method.
        """
        # this part check if the the records exceeds the maximum number of 325
        if self.model.objects.count() > 325:
            self.message_user(request, _("The maximum language number can the app support is 325"), messages.ERROR)
            return HttpResponseRedirect(request.META.get('HTTP_REFERER'))
        # check if the languages fields (ex: language_name_it) are available 
        try:
            # so will add them at the fieldsets 
            self.fieldsets = return_translations_fields_to_fieldsets(True, self.fieldsets, ["language_name"],_("Those fields for the translation system.\n If there is a language field is not field, the data will appear in the English form"), ["wide",])
            # return that view to the admin panel
            return super().add_view(request, form_url, extra_context)
        # are not available
        except:
            # so will add only the main fields to the fieldsets
            # return that view to the admin panel
            return super().add_view(request, form_url, extra_context)
        
                
        
    def change_view(self, request, object_id, form_url="", extra_context=None):
        """
        This function is responsible for displaying the update view form so you can change values

        Args:
            request (st): take the request object
            object_id (str): take the object to be updated
            form_url (str, optional): 
            extra_context (_type_, optional): 

        Returns:
            _type_: _description_
        """
        # check if the languages fields (ex: language_name_it) are available 
        try:
            # so will add them at the fieldsets 
            self.fieldsets = return_translations_fields_to_fieldsets(True, self.fieldsets, ["language_name"],_("Those fields for the translation system.\n If there is a language field is not field, the data will appear in the English form"), ["wide",])
            # return that view to the admin panel
            return super().change_view(request, object_id, form_url, extra_context=extra_context,
            )
        # are not available
        except:
            # so will add only the main fields to the fieldsets
            # return that view to the admin panel
            return super().add_view(request, form_url, extra_context)
        
    


admin.site.register([Governorate, Cites], ModelAdminDeletePermissionNo)
admin.site.register(Policy)
admin.site.register(LastStavedJSON)
admin.site.register(DefaultTextInWebpage, DefaultTextInWebpageAdmin)
admin.site.register(SupportedLanguages, SupportedLanguageAdmin)
admin.site.register(Country, CountryAdmin)
admin.site.register(WebsitePagesName, WebsitePagesNameAdmin)
admin.site.register(WebSiteImages, WebsiteImageAdmin)