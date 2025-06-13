import os, json
from django.contrib.gis.geoip2 import GeoIP2
from django.conf import settings
from django.http import HttpRequest
from django.http.response import HttpResponse as HttpResponse
from django.views.generic.base import TemplateResponseMixin
from django.core.cache import cache
from django.contrib.gis.geoip2 import GeoIP2
from django.shortcuts import get_object_or_404, redirect
from django.utils.translation import activate, get_language
from Users.models import ExtendedUser
from Users.user_cache import *
from BookstoreApp.utils import get_user_ip_function
from .models import Country, SupportedLanguages


############################################################################################################    
# Language and country system settings                                                                     #
############################################################################################################


            

class CountryLanguage(TemplateResponseMixin):
    
    def __init__(self):
        self.get_all_countries_from_db_if_not_in_cache()
        self.get_all_languages_from_db_if_not_in_cache()
        super().__init__()
    
    def get_all_countries_from_db_if_not_in_cache(self):
        """
        This method will work each time we want to search or get country from supported countries in the cache
        """
        get_countries_list_from_cache = cache.get("supported_countries")
        if get_countries_list_from_cache is None:
            supported_countries_list =  [country for country in Country.objects.all()] 
            cache.set("supported_countries",supported_countries_list, None)
            return supported_countries_list
        
            
    def get_all_languages_from_db_if_not_in_cache(self):
        """
        This method will work each time we want to search or get language from supported languages in the cache
        """
        get_countries_list_from_cache = cache.get("supported_language_dictionary")
        if get_countries_list_from_cache is None:
            supported_languages_dictionary = {}
            for language in SupportedLanguages.objects.all():
                supported_languages_dictionary[f"{language.language_code}"] = language
            cache.set("supported_language_dictionary",supported_languages_dictionary, None)
            return supported_languages_dictionary
            
            
    def add_to_cache_new_country_found_in_db(self, country):
        self.get_all_countries_from_db_if_not_in_cache()
        cache.set("supported_countries", self.get_all_supported_countries_list_from_cache().append(country), None)
    
    def get_all_supported_countries_list_from_cache(self):
        self.get_all_countries_from_db_if_not_in_cache()
        return cache.get("supported_countries")
            
    def search_for_country_in_db_and_cache_using_country_code(self, country_code):
        """
        This method will be used to search for country in first the cache then the db
        If the country is not exists in both cache and db then it will return None

        Args:
            country_code (string): take the country code
        Returns:
            the country object if exits otherwise return None
        """
        # make sure that the cache contain the supported countries list
        self.get_all_countries_from_db_if_not_in_cache()
        # get supported countries list
        get_supported_countries_from_cache = self.get_all_supported_countries_list_from_cache()
        # search for country in cache 
        for country in get_supported_countries_from_cache:
            # if country is found in the cache then return it
            if country_code == country.country_abbreviation[0:2]:
                return country
        # search in db
        country = Country.objects.filter(country_abbreviation__startswith=country_code)
        if country.exists():
            self.add_to_cache_new_country_found_in_db(country.first())
            return country.first()
        else:
            # return none because country is not found in cache neither db
            return None
                
    def get_supported_language_for_selected_country(self,country_, user_data):
        # will get the supported languages from db, because its many to many relationship
        if user_data["supported_languages_for_country"] != []:
            return user_data["supported_languages_for_country"]
        else:
            languages = SupportedLanguages.objects.filter(country=country_)
            if languages.exists():
                return [language for language in languages]
            else:
                return []
    
    def add_to_supported_languages_dictionary_cache(self, languages_dictionary):
        cache.set("supported_language_dictionary", languages_dictionary, None) 
        
    def search_for_language_in_cache_and_db(self, language_code):
        """
        This function will search in db or cache for a language and return it

        Args:
            language_code (str): take the language code
        Returns:
            the language object if exists, otherwise None
        """
        language_dict = cache.get("supported_language_dictionary")
        # using try and exception to find the language in dictionary or not
        try:
            return language_dict[f"{language_code}"]
        except:
            language_dict = self.get_all_languages_from_db_if_not_in_cache()
            # search in the db
            language = SupportedLanguages.objects.filter(pk__startswith=language_code)
            if language.exists():
                language_dict.update({f"{language.first().language_code}":language.first()})
                self.add_to_supported_languages_dictionary_cache(language_dict)
                return language.first()
            else:
                return None
            
    def country_from_ip_verification(self,request, user_data_dictionary):
        """
        This method will will work only if any user dose not have a selected country
        Using the user ip, it will get the country code, then search in the db and the cache using that code, we return the country object if it exists otherwise return None

        Args:
            country_code (_type_): _description_
            user_is_authenticated (_type_): _description_
            user_data (_type_): _description_
        """
        geo_ip = GeoIP2()
        get_user_ip = get_user_ip_function(request)
        # check if the user is not the host
        if get_user_ip[1]:
            # get the country code from the user ip
            country_code = geo_ip.country_code(get_user_ip[0])
            # search in the db and cache
            get_country = self.search_for_country_in_db_and_cache_using_country_code(country_code)
            # if country found
            if get_country is not None:
                # update the user data dictionary and then return it
                user_data_dictionary["selected_country"] = get_country
                # get the supported languages for that country
                user_data_dictionary["supported_languages_for_country"] = self.get_supported_language_for_selected_country(get_country, user_data_dictionary)
                # del un wanted var
                del geo_ip, get_user_ip, country_code, get_country
                return user_data_dictionary
            else:
                user_data_dictionary["selected_country"] = None
                get_english_language = self.search_for_language_in_cache_and_db("en")
                user_data_dictionary["supported_languages_for_country"] = [get_english_language,]
                user_data_dictionary["selected_language"] = get_english_language
                del geo_ip, get_user_ip, country_code, get_country
                return user_data_dictionary
        # when the access ip is not a host ip
        else:
            user_data_dictionary["selected_country"] = None
            get_english_language = self.search_for_language_in_cache_and_db("en")
            user_data_dictionary["supported_languages_for_country"] = [get_english_language,]
            user_data_dictionary["selected_language"] = get_english_language
            del geo_ip, get_user_ip
            return user_data_dictionary
        
    def get_user_selected_country(self, request):
        """
        This method will return the selected country and also update the needed data fro the any user visit the site
        

        Args:
            request (str): request from the page

        Returns:
            db object of selected country
        """
        selected_country = None
        # get the user ip, if the request come form anonymous user
        get_user_ip = get_user_ip_function(request)
        # get user registered data
        get_user_registered_data = request.user
        # check if the request come form an anonymous user
        if not get_user_registered_data.is_authenticated:
            # user cache system
            anonymous_user_data_cache = NotRegisteredUser(get_user_ip[0])
            # check if the user exists in the cache (not the first time to visit but still not registered (reloaded the page))
            selected_country = anonymous_user_data_cache.get_specific_anonymous_user_data("selected_country")
            # check if that anonymous user selected country exists in the cache
            if selected_country is not None:
                # update the anonymous user data to add the the lis of supported languages for selected country, it should be the official language of the country and the english language
                anonymous_user_data_cache.add_specific_data_to_cache("supported_languages_for_country", self.get_supported_language_for_selected_country(selected_country, anonymous_user_data_cache.get_anonymous_user_data()))
                # return the selected country of the anonymous user that retrieved form the cache
                return selected_country
            # the selected country dose not exists in the cache so it will be selected base on the country get from ip, "It works only with client user not host, for the host user the country will be non and the language will be by default English"    
            else:
                # get the user country from ip using lib GeoIP2
                # get the user updated data dict after found the country from ip
                user_data = self.country_from_ip_verification(request, anonymous_user_data_cache.get_anonymous_user_data())
                anonymous_user_data_cache.add_update_anonymous_user_data(user_data)
                return user_data["selected_country"]
                                            
        else:
            # user signed up
            registered_user_data = RegisterUser(get_user_registered_data.user_id)
            # get the selected country from cache
            selected_country = registered_user_data.get_specific_registered_user_data("selected_country")
            # check if the selected country exists in our system
            if selected_country is not None:
                # update the registered user cache data
                # update the supported language for country list
                registered_user_data.add_specific_data_to_cache("supported_languages_for_country", self.get_supported_language_for_selected_country(selected_country, registered_user_data.get_user_registered_data()))
                # return the selected country
                return selected_country
            else:
                # get the user country from ip using lib GeoIP2
                # get the user updated data dict after found the country from ip
                user_data = self.country_from_ip_verification(request, registered_user_data.get_user_registered_data())
                # update the db
                db_obj = ExtendedUser.objects.filter(pk=request.user.pk).update(user_country=user_data["selected_country"])
                # add the db object to the cache
                user_data["user_object"] = ExtendedUser.objects.get(pk=request.user.pk)
                registered_user_data.add_update_user_registered_data(user_data)
                return user_data["selected_country"]
    
    def get_user_selected_language(self, request):
        # check if the user is authenticated
        if not request.user.is_authenticated:
            # user cache system
            anonymous_user_cache = NotRegisteredUser(get_user_ip_function(request)[0])
            return anonymous_user_cache.get_specific_anonymous_user_data("selected_language")
        else:
            # user cache system
            registered_user_cache = RegisterUser(request.user.pk)
            return registered_user_cache.get_specific_registered_user_data("selected_language")
        
    def get_current_user_data_from_cache(self, request):
        if request.user.is_authenticated:
            return RegisterUser(request.user.pk).get_user_registered_data()
        else:
            return NotRegisteredUser(get_user_ip_function(request)[0]).get_anonymous_user_data()

            
    
def get_supported_languages_for_country(country_):
    """
    This function take a specific country db object and return a list of supported languages for specified country

    Args:
        country_ (db object): _description_
    Returns:
        list: list of supported languages for specified country
    """
    return [language for language in SupportedLanguages.objects.filter(country=country_)]

def change_displayed_i18n_language(language_code):
    previous_language = get_language()
    activate(language_code)
    return previous_language
    
def search_for_country_in_cache_and_db_using_pk(country_pk):
    # search in cache
    get_countries_from_cache = cache.get("supported_countries")
    if get_countries_from_cache is not None:
        for country in get_countries_from_cache:
            if country.pk == country_pk:
                return country
    # in not in cache or cache is empty
    return get_object_or_404(Country, pk=country_pk)
            
def update_user_country(request, pk):
    """
    the function is used to update the user country, authenticated or not, and filter the supported languages passed on that

    Args:
        request (string): the request given from the link
        pk (string): the pk  of the country

    Returns:
        redirect to the same page
    """
    # get the country pk from the kwargs, and then get the country object from db using pk
    get_country = search_for_country_in_cache_and_db_using_pk(pk)
    if not request.user.is_authenticated:
        # get_languages_spoken_in_that country
        supported_languages_for_country_list = get_supported_languages_for_country(get_country)
        user_ip = get_user_ip_function(request)
        # anonymous user
        anonymous_user_class = NotRegisteredUser(user_ip[0])
        # get the anonymous user data from cache
        anonymous_user_data_in_cache = anonymous_user_class.get_anonymous_user_data()
        # update the data
        anonymous_user_data_in_cache["selected_country"] = get_country
        anonymous_user_data_in_cache["supported_languages_for_country"] = supported_languages_for_country_list
        anonymous_user_class.add_update_anonymous_user_data(anonymous_user_data_in_cache)
        del get_country, supported_languages_for_country_list, user_ip, anonymous_user_class, anonymous_user_data_in_cache
    else:
        # update the user db data
        ExtendedUser.objects.filter(pk=request.user.pk).update(user_country=get_country)
        ExtendedUser.objects.get(pk=request.user.pk).save()
        
        del get_country
    # create redirect url to the same page of the request
    redirect_url = request.META.get('HTTP_REFERER')
    return redirect(redirect_url)
    
def update_user_language(request, pk):
    # get an instance of the the CountryLanguage object
    country_language = CountryLanguage()
    # get the language selected object
    language = country_language.search_for_language_in_cache_and_db(pk)
    if request.user.is_authenticated:
        ExtendedUser.objects.filter(pk=request.user.pk).update(user_preferred_language=language)
        ExtendedUser.objects.get(pk=request.user.pk).save()
        del language, country_language
    # if not yet logged in (anonymous user)    
    else:
        # get the anonymous user data from cache
        anonymous_user_data = NotRegisteredUser(get_user_ip_function(request)[0])
        # update the selected language for that user in cache
        anonymous_user_data.add_specific_data_to_cache("selected_language", language)
        # del
        del anonymous_user_data, language, country_language
                
     # change the site language for the user
    pervious_language = change_displayed_i18n_language(pk[0:2])
    redirect_url = request.META.get('HTTP_REFERER').replace(f"/{pervious_language}/", f"/{get_language()}/")
    return redirect(redirect_url)
                
                
                
   
                
        
    
    

