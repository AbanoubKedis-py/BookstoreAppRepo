from typing import Any
# django.http imports
from django.http import HttpRequest
from django.http.response import HttpResponse as HttpResponse, Http404
# django.shortcuts imports
from django.shortcuts import render, redirect
# django.views imports
from django.views.generic import TemplateView

# django.contrib imports

# django.core imports
from django.core.cache import cache

from django.template.defaultfilters import slugify

# import from may project apps
from BooksStoreProjectSetting.models import SupportedLanguages
from Users.models import ExtendedUser
from BooksStoreProjectSetting.language_country_system import CountryLanguage, get_supported_languages_for_country
from BooksStoreProjectSetting.models import DefaultTextInWebpage, WebSiteImages
from .utils import get_user_ip_function
from Users.user_cache import RegisterUser, NotRegisteredUser

from django.utils.translation import get_language

# Import the geo lib
from django.contrib.gis.geoip2 import GeoIP2
from ip2geotools.databases.noncommercial import DbIpCity


# Import django translations
from django.utils.translation import get_language, activate, gettext_lazy as _



# Create your views here.
# Home page with Function-Based View 
# def bookstore_home(request):
#     return render(request,'base.html')


class BooksStorePageText():
    def get_all_page_text(self, context_data=dict):
        """
        This function will get all the page text and add it to the webview context data
        First will check in the cache then in the db

        Args:
            context_data (dict):
        """
        # get the text form the cache
        get_page_text_dir_from_cache = cache.get("home_page_text")
        # check if the page text exists in the cache
        if get_page_text_dir_from_cache is not None:
            for text in get_page_text_dir_from_cache.keys():
                context_data[text] = get_page_text_dir_from_cache[text]
            return context_data
        else:
            get_text_from_db = DefaultTextInWebpage.objects.filter(wpn__wpn_name="home_page").select_related("wpn")
            if get_text_from_db.exists():
                text_dict = {}
                for text in get_text_from_db:
                    text_dict[text.dtw_title] = text
                context_data.update(text_dict)
                cache.set("home_page_text", text_dict, None)
            return context_data
        
        
    def get_all_navbar_text(self, context_data=dict):
        """
        This function will get all the page text and add it to the webview context data
        First will check in the cache then in the db

        Args:
            context_data (dict):
        """
        # get the text form the cache
        get_page_text_dir_from_cache = cache.get("top_navbar_text")
        # check if the page text exists in the cache
        if get_page_text_dir_from_cache is not None:
            for text in get_page_text_dir_from_cache.keys():
                context_data[text] = get_page_text_dir_from_cache[text]
            return context_data
        else:
            get_text_from_db = DefaultTextInWebpage.objects.filter(wpn__wpn_name="top_navbar").select_related("wpn")
            if get_text_from_db.exists():
                text_dict = {}
                for text in get_text_from_db:
                    text_dict[text.dtw_title] = text
                context_data.update(text_dict)
                cache.set("top_navbar_text", text_dict, None)
            return context_data
    
    def get_all_footer_text(self, context_data=dict):
        """
        This function will get all the page text and add it to the webview context data
        First will check in the cache then in the db

        Args:
            context_data (dict):
        """
        # get the text form the cache
        get_page_text_dir_from_cache = cache.get("footer_text")
        # check if the page text exists in the cache
        if get_page_text_dir_from_cache is not None:
            for text in get_page_text_dir_from_cache.keys():
                context_data[text] = get_page_text_dir_from_cache[text]
            return context_data
        else:
            get_text_from_db = DefaultTextInWebpage.objects.filter(wpn__wpn_name="footer").select_related("wpn")
            if get_text_from_db.exists():
                text_dict = {}
                for text in get_text_from_db:
                    text_dict[text.dtw_title] = text
                context_data.update(text_dict)
                cache.set("footer_text", text_dict, None)
            return context_data
        
    
        
        

# Viewing Home Page using Django CBV (Class-Based View)
class BookstoreHome(TemplateView):
    template_name = 'base.html'
    displayed_selected_language = None
    page_text = BooksStorePageText()
    language_system = CountryLanguage()
    selected_country = None
    user_data = None
    called_from_function_view = False
    
    def dispatch(self, request, *args, **kwargs):
        url_if_exists = self.apply_language_country_system(request)
        # check if the user selected language and the website language are not equal
        # then it return the url to change the language
        # check if the dispatch method is called form another cbv or from function view
        if not self.called_from_function_view:
            if url_if_exists is not None:
                return redirect(url_if_exists)
        else:
            if url_if_exists is not None:
                return url_if_exists
            else:
                return None
        return super().dispatch(request, *args, **kwargs)
    
    def apply_language_country_system(self, request):
        # get the selected country
        self.selected_country = self.language_system.get_user_selected_country(request)
        # get selected language
        self.displayed_selected_language = self.language_system.get_user_selected_language(request)
        # get the user multi-use data from cache
        self.user_data = self.language_system.get_current_user_data_from_cache(request)
        # check if the can language is not none
        if self.displayed_selected_language is not None:
            # check if the language is arabic
            if self.displayed_selected_language.language_code[0:2] == "ar":
                # change the template to arabic
                self.template_name = 'base_arabic.html'
            # check if the user selected language is not activated in the i18n
            if get_language() != self.displayed_selected_language.language_code[0:2]:
                # update the page url
                url = request.META.get('PATH_INFO').replace(get_language(),self.displayed_selected_language.language_code[0:2])
                # activate the user selected language
                activate(self.displayed_selected_language.language_code[0:2])
                return url
            
    def get_language_system_context_data(self, context_data):
        # get supported countries from
        context_data["supported_countries"] = self.language_system.get_all_supported_countries_list_from_cache()
        # get languages for selected country
        context_data["selected_country"] = self.selected_country
        # get the supported languages for selected country
        context_data["supported_languages"] = self.user_data["supported_languages_for_country"]
        # get the selected language
        context_data["selected_language"] = self.displayed_selected_language
        return context_data
    
    def get_page_default_text(self, context_data, page_name):
        get_context_data_from_cache = cache.get(f"{page_name}_text")
        if get_context_data_from_cache is not None:
            for text in get_context_data_from_cache.keys():
                context_data[text] = get_context_data_from_cache[text]
            return context_data
        else:
            get_context_data_from_db = DefaultTextInWebpage.objects.filter(wpn__wpn_name=page_name).select_related("wpn")
            if get_context_data_from_db.exists():
                context_data_dict = {}
                for text in get_context_data_from_db:
                    context_data_dict[text.dtw_title] = text
                context_data.update(context_data_dict)
                cache.set(f"{page_name}_text", context_data_dict, None)
                
                return context_data
            else:
                raise Http404(_("Page not found"))
    
    def get_context_data(self, **kwargs):
        context_data = super().get_context_data(**kwargs)
        context_data = self.get_language_system_context_data(context_data)
        context_data = self.page_text.get_all_navbar_text(context_data)
        
        return context_data
    
    def get_page_static_images(self, context_data, page_name):
        """
        This method will be called in all the sub classes that inherit from the BookstoreHome and inside itself to do the following task.
        Take the context data dictionary and the page name to search for all the static images for that page, in the database and cache, then add them to the context data dictionary and return it.

        Args:
            context_data (dict): will take the context data dictionary
            page_name (str): will take the page name
        """
        # If the images of the page are not exists in the cache, so we gonna search in the DB
        if cache.get(f"{page_name}_img") is None:
            # Here we get all the static images in the account_page
            get_all_account_page_static_images = WebSiteImages.objects.select_related("wpn").filter(wpn__wpn_name=page_name)
            # iter to put all the images object in the context dic
            # create a dic variable to add all images objects
            images_dic = {}
            for img_obj in get_all_account_page_static_images:
                images_dic[f"{img_obj.wsi_image_name}"] = img_obj
            
            # pass the context modified to the cache
            #adding to images_dic context
            # i used this way, because passing the context directly to the cache, it makes errors
            cache.set(f"{page_name}_img", images_dic, timeout=None)# cache for uncertain period of time
            images_dic.update(context_data)
            # make context = images dic
            context_data = images_dic
            return context_data
        # if the context exists in the cache
        else:
            # take the result form the cache
            images_dic = cache.get("account_page_img")
            images_dic.update(context_data)
            context_data = images_dic
            return context_data
        
    
    
    def extend_template_variable(self, context_data, language_code):
        # check what language is the current web site language for user
        if (language_code == "ar"):
            # extend the arabic template (rtl template)
            context_data["extend_template"] = "base_arabic.html"
            return context_data
        else:
            # extend the english template (ltr template)
            context_data["extend_template"] = "base.html"
            return context_data
        


        
    
    
    
class AboutUsPage(BookstoreHome):
    template_name =  "app_templates/about_us.html"
    
    def dispatch(self, request, *args, **kwargs):
        # apply the language system
        url_if_exits = self.apply_language_country_system(request)
        if url_if_exits is not None:
            return redirect(url_if_exits)
        return super().dispatch(request, *args, **kwargs)
    
    def get_template_names(self):
        # confirm the change of template name
        return ["app_templates/about_us.html",]
    
    
    def get_context_data(self, **kwargs):
        context_data = super().get_context_data(**kwargs)
        # add the language system context data
        context_data = self.get_language_system_context_data(context_data)
        # add the top navbar text
        context_data = self.page_text.get_all_navbar_text(context_data)
        # add the page context data
        context_data = self.get_about_us_context_data(context_data)
        # add the page images
        context_data = self.get_about_us_page_images(context_data)
        # extend variable
        context_data = self.extend_template_variable(context_data, get_language())
        # return the context data dictionary
        return context_data
    

    def get_about_us_context_data(self, context_data):
        # first get the context data from cache if exists
        get_context_data_from_cache = cache.get(f"about_us_text")
        # check if the cache have those data
        if get_context_data_from_cache is not None:
            # add the data to context_data dictionary
            for text in get_context_data_from_cache.keys():
                context_data[text] = get_context_data_from_cache[text]
            # return context data dictionary
            return context_data
        # not exists in cache
        else:
            # get those data from db and then but them to cache
            page_name = "about_us"
            get_context_data_from_db = DefaultTextInWebpage.objects.filter(wpn__wpn_name=page_name).select_related("wpn")
            # check if the data page containing the context data
            if get_context_data_from_db.exists():
                context_data_dict = {}
                for text in get_context_data_from_db:
                    context_data_dict[text.dtw_title] = text
                # add the context data to context_data dictionary
                context_data.update(context_data_dict)
                # add the context data to cache
                cache.set(f"about_us_text", context_data_dict, None)
                
                return context_data
            else:
                # if the data page containing the context data does not exists in db
                # raise a 404 error
                raise Http404(_("Page not found"))
            
    def get_about_us_page_images(self, context_data):
        # first get the context data from cache if exists
        get_context_data_from_cache = cache.get(f"about_us_img")
        # check if the cache have those data
        if get_context_data_from_cache is not None:
            # add the data to context_data dictionary
            for img in get_context_data_from_cache.keys():
                context_data[img] = get_context_data_from_cache[img]
            # return context data dictionary
            return context_data
        # not exists in cache
        else:
            # get those data from db and then but them to cache
            page_name = "about_us"
            get_context_data_from_db = WebSiteImages.objects.filter(wpn__wpn_name=page_name).select_related("wpn")
            # check if the data page containing the context data
            if get_context_data_from_db.exists():
                context_data_dict = {}
                for img in get_context_data_from_db:
                    context_data_dict[img.wsi_image_name] = img
                # add the context data to context_data dictionary
                context_data.update(context_data_dict)
                # add the context data to cache
                cache.set(f"about_us_img", context_data_dict, None)
                return context_data
            else:
                # if the data page containing the context data does not exists in db
                # raise a 404 error
                return context_data
            
            
class AddBooksFromExcelAdmin(BookstoreHome):
    template_name = "admin_templates/add_books_sheet.html"
    
    def get_template_names(self):
        return ["admin_templates/add_books_sheet.html",]
        
    

        
    
    
# # functions views
# def change_page_language(request, language_page):
#     # check if the request come form non authenticated user or AnonymousUser
#     if not request.user.is_authenticated:
#         # get the user ip
#         user_ip = get_user_ip_function(request)[0]
#         # user cache system
#         user_cache = NotRegisteredUser(user_ip)
        
#     # if the user is authenticated or not AnonymousUser
#     else:
#         # update the cache with the new selected language
#     return redirect(f"{request.headers['Referer']}")
    

    
