import os
from collections.abc import Callable, Sequence
from typing import Any
from django.contrib.admin import AdminSite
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
from django.utils.translation import get_language
from .models import Country,Governorate,Cites, Policy, DefaultTextInWebpage, WebSiteImages, WebsitePagesName, SupportedLanguages, AdminAreaType, AdminArea
from .language_json_method import create_get_update_delete_language_from_json_file
from .admin_supplement import return_translations_fields_to_fieldsets
from .forms import DefaultTextInWebpageForm, WebSiteImagesFrom, AdminAreaTypeForm, AdminAreaForm
from .admin_filters import AdminAreaTypeCustomFilter
from import_export.admin import ImportExportModelAdmin, ExportActionMixin, ExportActionModelAdmin
from .import_export_resources import AdminAreaResource




# Register your models here.


class BooksStoreProjectSettingAddressesAdminArea(AdminSite):
    site_header = _("BSPS Addresses Admin Area")
    site_title = _("Books Store Project Setting Admin Addresses")
    index_title = _("Welcome to the Books Store Project Setting Admin Addresses")
    
    def each_context(self, request):
        context = super().each_context(request)

        
        # context["available_apps"][0]["name"] = self.site_header
        # print("context: ", context)
        return context
    
    def get_app_list(self, request):
        app_list = super().get_app_list(request)
        app_list.append({
            "name": "Website Text Management",   # app title, will be displayed on the admin panel
            "app_label": "website_text_management", # app label, used for URLs and permissions
            "models": [
                {
                    "name": "Default Text In Webpage", # the name of the model that will be shown in the admin panel
                    "object_name": "DefaultTextInWebpage", # the name of the model class
                    "admin_url": f"/{get_language()}/admin-addresses/BooksStoreProjectSetting/defaulttextinwebpage/",  # link to the model
                    "add_url": f"/{get_language()}/admin-addresses/BooksStoreProjectSetting/defaulttextinwebpage/add/", # link to add db object for that models
                },
            ]
        })
        # This is a reference **** 
        # new_list = [
        #     {
        #         'name': 'Test',
        #         'app_label': 'test',
        #         'has_module_perms': True,
        #         'models': [
        #             {'model': DefaultTextInWebpage, 'name': 'Default Texts in Webpages', 'object_name': 'DefaultTextInWebpage', 'perms': {'add': True, 'change': True, 'delete': True, 'view': True}, 'admin_url': '/en/admin-addresses/BooksStoreProjectSetting/defaulttextinwebpage/', 'add_url': '/en/admin-addresses/BooksStoreProjectSetting/defaulttextinwebpage/add/', 'view_only': False}
        #         ]
        #     },
            
        #     {
        #         'name': _("Addresses Management"),
        #         'app_label': 'BooksStoreProjectSetting',
        #         'app_url': '/en/admin-addresses/BooksStoreProjectSetting/',
        #         'has_module_perms': True,
        #         'models': [
        #             {'model': Cites, 'name': 'Cites', 'object_name': 'Cites', 'perms': {'add': True, 'change': True, 'delete': False, 'view': True}, 'admin_url': '/en/admin-addresses/BooksStoreProjectSetting/cites/', 'add_url': '/en/admin-addresses/BooksStoreProjectSetting/cites/add/', 'view_only': False},
        #             {'model': Country , 'name': 'Countries', 'object_name': 'Country', 'perms': {'add': True, 'change': True, 'delete': True, 'view': True}, 'admin_url': '/en/admin-addresses/BooksStoreProjectSetting/country/', 'add_url': '/en/admin-addresses/BooksStoreProjectSetting/country/add/', 'view_only': False},
        #             {'model': Governorate, 'name': 'Governorates', 'object_name': 'Governorate', 'perms': {'add': True, 'change': True, 'delete': False, 'view': True}, 'admin_url': '/en/admin-addresses/BooksStoreProjectSetting/governorate/', 'add_url': '/en/admin-addresses/BooksStoreProjectSetting/governorate/add/', 'view_only': False}
        #         ]
        #     }
        # ]
        # ***
        new_list = []
        addresses_models_ref = ["Country", "Governorate", "Cites", "AdminAreaType"]
        website_text_models_ref = ["DefaultTextInWebpage"]
        for app in app_list:
            if app["app_label"] == "BooksStoreProjectSetting":
                models_list = []
                for model in app["models"]:
                    if model["object_name"] in addresses_models_ref:
                        models_list.append(model)
                app["models"] = models_list
            elif app["app_label"] == "website_text_management":
                models_list = []
                for model in app["models"]:
                    if model["object_name"] in website_text_models_ref:
                        models_list.append(model)
                app["models"] = models_list
            new_list.append(app)
        # print("\napp_list: ", app_list)
        return new_list


class AdminAreaTypeModelAdmin(ModelAdmin):
    class Media:
        css = {
            "all": ["css/admin_css/repeated.css", ],
        }
        js = ("js/utils/copy_input_text_value_to.js", "js/utils/input_number_range_not_exceed.js")
        
    fieldsets = (
        (_("Main fields"),
            {
                "fields": ["aat_name", "aat_level","aat_description", ],
                "description": _("Those are the main fields for this database table"),
                "classes": ["wide"],
            } ,
        ),
    )
    list_display = ["__str__", "aat_level"]
    form = AdminAreaTypeForm
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs
    
    
    def add_view(self, request, form_url="", extra_context = None):
        try:
            self.fieldsets = return_translations_fields_to_fieldsets(True, self.fieldsets, ["aat_name","aat_description"],_("Those are the main fields for this database table"), ["wide",])
            return super().add_view(request, form_url, extra_context)
        except:
            return super().add_view(request, form_url, extra_context)
        
    def change_view(self, request, object_id, form_url="", extra_context=None):
        try:
            self.fieldsets = return_translations_fields_to_fieldsets(True, self.fieldsets,["aat_name","aat_description"],_("Those are the main fields for this database table"), ["wide",])
            return super().change_view(request, object_id, form_url="", extra_context=None)
        except:
            return super().change_view(request, object_id, form_url="", extra_context=None)
        
    
    def has_delete_permission(self, request, obj=None):
        return True
    
    
class AdminAreaModelAdmin(ImportExportModelAdmin, ExportActionModelAdmin):
    class Media:
        css = {
            "all": ("css/admin_css/import_export_custom.css",)
        }
        js = ("js/utils/copy_input_text_value_to.js","js/admin_js/import_export_custom.js") 
    fieldsets = (
        (_("Main fields"),
            {
                "fields": ["country", "aa_parent","aa_type","aa_code", "aa_name", "aa_local_name", "aa_description", "aa_postal_code_list"],
                "description": _("Those are the main fields for this database table"),
                "classes": ["wide"],
            } ,
        ),
    )
    list_filter = ["aa_code","aa_name", AdminAreaTypeCustomFilter]
    list_display = ["aa_code","__str__", "aa_type",]
    # show_change_form_export = False
    form = AdminAreaForm
    resource_classes = [AdminAreaResource,]
    
    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)
        # Force the form to have media
        form.media
        return form
    
    
    
    def add_view(self, request, form_url="", extra_context = None):
        try:
            self.fieldsets = return_translations_fields_to_fieldsets(True, self.fieldsets, ["aa_name", "aa_local_name", "aa_description"],_("Those are the main fields for this database table"), ["wide",])
            return super().add_view(request, form_url, extra_context)
        except:
            return super().add_view(request, form_url, extra_context)
        
    def change_view(self, request, object_id, form_url="", extra_context=None):
        try:
            self.fieldsets = return_translations_fields_to_fieldsets(True, self.fieldsets,["aa_name", "aa_local_name", "aa_description"],_("Those are the main fields for this database table"), ["wide",])
            return super().change_view(request, object_id, form_url="", extra_context=None)
        except:
            return super().change_view(request, object_id, form_url="", extra_context=None)
        
    
    def has_delete_permission(self, request, obj=None):
        return True
    
    
    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        # This function is used with the foreignkey fields
        # i used it to filter the admin area type (aat) db objs by the aat_level to give me only the objects that has the level 1
        # if db_field.name == "aa_type":
        #     kwargs["queryset"] = AdminAreaType.objects.filter(aat_level=1)
        return super().formfield_for_foreignkey(db_field, request, **kwargs)
    
    
    

bookstore_project_setting_addresses_admin_area = BooksStoreProjectSettingAddressesAdminArea(name="bookstore_project_setting_addresses_admin_area")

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
admin.site.register(AdminAreaType, AdminAreaTypeModelAdmin)
admin.site.register(AdminArea, AdminAreaModelAdmin)
bookstore_project_setting_addresses_admin_area.register(AdminAreaType, AdminAreaTypeModelAdmin)
bookstore_project_setting_addresses_admin_area.register(AdminArea, AdminAreaModelAdmin)
bookstore_project_setting_addresses_admin_area.register([Governorate, Cites], ModelAdminDeletePermissionNo)
admin.site.register(Policy)
bookstore_project_setting_addresses_admin_area.register(DefaultTextInWebpage, DefaultTextInWebpageAdmin)
admin.site.register(SupportedLanguages, SupportedLanguageAdmin)
admin.site.register(Country, CountryAdmin)
bookstore_project_setting_addresses_admin_area.register(Country, CountryAdmin)
admin.site.register(WebsitePagesName, WebsitePagesNameAdmin)
admin.site.register(WebSiteImages, WebsiteImageAdmin)
admin.site.register(DefaultTextInWebpage, DefaultTextInWebpageAdmin)