from django.contrib.auth.forms import AuthenticationForm
from django.db.models.base import Model as Model
from django.db.models.query import QuerySet
from django.shortcuts import render, redirect, get_object_or_404
from django.utils.translation import gettext_lazy as _, get_language, activate
from django.utils import timezone
from django.utils.decorators import method_decorator
from django_htmx.http import HttpResponseClientRedirect
from django.contrib.messages.views import SuccessMessageMixin
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.contrib.auth.views import LogoutView, LoginView, PasswordChangeView
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.hashers import check_password
from django.views.generic import FormView, CreateView, UpdateView, ListView, DeleteView
from django.views import View
from django.views.decorators.cache import cache_page
from django.conf import settings
from django.forms.models import model_to_dict
from datetime import datetime, timedelta
import pyotp
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.core.cache import cache
from django.db.models import F
from django.urls import reverse, reverse_lazy
from .models import ExtendedUser, Address
from django.http import HttpRequest, HttpResponse, Http404
from django.contrib import messages
from .forms import NewUserCreationForm, UserAuthenticationForm, ChangeForgottenPasswordForm, UserChangePasswordForm, ChangeAccountHolderNameForm, ChangeUsernameForm, ChangeEmailForm,ChangePhoneNumberForm, AddressForm
from .models import ExtendedUser, upload_user_profile_image, validate_image_extensions, OTPVerifications, send_otp_to_email_or_phone_when_user_ask
from BooksStoreProjectSetting.models import WebSiteImages, DefaultTextInWebpage, Country, AdminArea
from BooksStoreProjectSetting.language_country_system import CountryLanguage
from BookstoreApp.utils import get_user_ip_function
from .utils import create_otp_with_interval
from .user_cache import RegisterUser, NotRegisteredUser
from BookstoreApp.views import BookstoreHome
import re

# import from other apps in the project


# Import the django cbv
from django.views.generic.detail import DetailView
from django.views.generic.edit import UpdateView
from django.views.generic.base import RedirectView, TemplateView

# Functions need
    
# @method_decorator(cache_page(settings.MY_CACHE_SITE_PAGE_TIME_DICT['login'], cache="site-pages"), name="dispatch")    
class Login(LoginView, BookstoreHome):
    template_name = "login2.html"
    authentication_form = UserAuthenticationForm
    
    displayed_selected_language = None
    
    
    def get_template_names(self):
        return ["login2.html",]
    
    def dispatch(self, request, *args, **kwargs):
        # check if there is a post request coming from the login page
        if request.user.is_authenticated:
            return redirect("Users:profile", self.request.user.username)
        if request.method == "POST":
            username = request.POST.get("username")
            is_email = False
            user = None
            # check if the field of the user name contain email also
            if re.search("^\S+@\S+\.\S+$", username):
                user = get_user_model().objects.filter(email=username)
                is_email = True
            else:
                user = get_user_model().objects.filter(username=username)
                
            if user.exists():
                if not user.first().is_active:
                    messages.error(request, _("The account is not activated"))
                    if is_email:
                        return redirect("Users:email-verification-otp", username=user.first().username)
                    else:
                        return redirect("Users:email-verification-otp", username=username)
                    
                    
                else:
                    # if the user enter a email not username
                    if is_email:
                        self.authentication_form.is_username = False
                        self.authentication_form.username_if_user_use_email = user.first().username
                        self.next_page = f"/users/profile/{user.first().username}/"
                    else:
                        self.next_page = f"/users/profile/{username}/"
        # the request is a get request               
        # check if the request come form non authenticated user or AnonymousUser
        else:
            # apply the country language system
            url_if_exists = self.apply_language_country_system(request)
            if url_if_exists is not None:
                return redirect(url_if_exists)
            
        return super().dispatch(request, *args, **kwargs)
    
    def get_login_page_default_text(self, context_data):
        page_name = "login_page"
        # first get the context data from cache if exists
        get_context_data_from_cache = cache.get(f"{page_name}_text")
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
            get_context_data_from_db = DefaultTextInWebpage.objects.filter(wpn__wpn_name=page_name).select_related("wpn")
            # check if the data page containing the context data
            if get_context_data_from_db.exists():
                context_data_dict = {}
                for text in get_context_data_from_db:
                    context_data_dict[text.dtw_title] = text
                # add the context data to context_data dictionary
                context_data.update(context_data_dict)
                # add the context data to cache
                cache.set(f"{page_name}_text", context_data_dict, None)
                
                return context_data
            else:
                # if the data page containing the context data does not exists in db
                # raise a 404 error
                raise Http404(_("Page not found"))
    def get_context_data(self, **kwargs):
        context_data =  super().get_context_data(**kwargs)
        context_data = self.get_language_system_context_data(context_data)
        context_data = self.get_login_page_default_text(context_data)
        
        # extend variable
        context_data = self.extend_template_variable(context_data, get_language())
        
        # page navigator
        context_data.update({"page_navigator":[["BookstoreApp:home_page", _("Home"),],["Users:login",_("Login")],]})
        return context_data
    
class Logout(LogoutView, SuccessMessageMixin):
    success_message = _("You have been successfully logged out")
    http_method_names = ["post", "get",]
    
    def dispatch(self, request, *args, **kwargs):
        try:
            user_data1 = cache.get(kwargs["username"])
            user_data2 = cache.get(user_data1.user_id)
            cache.delete(user_data1.username)
            cache.delete(f"{user_data1.user_id}")
            cache.delete(f"{request.user.user_id}_access_and_security_verified")
            logout(request)
            return redirect("/")
        except:
            pass
        return super().dispatch(request, *args, **kwargs)
    
class UserProfile(DetailView, BookstoreHome):
    model = ExtendedUser
    template_name = 'account_page.html'
    context_object_name = "user"
    object = None
    
    
    def dispatch(self, request, *args, **kwargs):
        # add language system
        url_if_exists = self.apply_language_country_system(request)
        if url_if_exists is not None:
            return redirect(url_if_exists)
        return super(UserProfile, self).dispatch(request, *args, **kwargs)
    
    def get_template_names(self):
        return ["account_page.html",]
    
    def get_context_data(self, **kwargs):
        # here get the context dic of the class
        context_data = super(UserProfile, self).get_context_data(**kwargs)
        # # add language system context data
        context_data = self.get_language_system_context_data(context_data)
        # get the page default text
        context_data = self.get_page_default_text(context_data, "account_page")
        # template base direction (rtl or ltr)
        context_data = self.extend_template_variable(context_data, get_language())
        # get the page images
        context_data = self.get_page_static_images(context_data, "account_page")
        # return the modified context
        return context_data
    
    def get_object(self):
        user_obj = None
        # check if the user object exists in the cache or not
        # if not in the cache
        if cache.get(f"{self.kwargs['username']}") is None:
            # search about the user using username form the self.kwargs
            user_obj = get_user_model().objects.get(username=self.kwargs['username'])
            # pass the result to the cache, so if the user request it agin, we will take it from the cache until the user is log out
            cache.set(f"{user_obj.username}", user_obj, timeout=None)
        # if in the cache
        else:
            # take the object form the cache
            user_obj = cache.get(f"{self.kwargs['username']}")
        return user_obj

class UserAddressesList(ListView, BookstoreHome):
    template_name = "addresses_list.html"
    model = Address
    context_object_name = "addresses_obj"
    object_list = []
    paginate_by = 5
    ordering = ["is_default",]
    allow_empty = True

    def get(self, request, *args, **kwargs):
        # This method will be called at when the request is sent from use
        """ In order for this to work, you should have the user_data_dict saved in cache under the user_id key, otherwise it will
            generate an error
        """
        # get the user_data_dict from cache
        user_data_dict = cache.get(str(self.request.user.user_id))
        # check if the user_address and user_default_address keys are return a None Value, which means that they are not initialized yet cache
        if user_data_dict["user_addresses"] is None and user_data_dict["user_default_address"] is None:
            # get the user_addresses from the db and put them into cache when the user access the page "my addresses"
            # this line store all the normal address from the db
            user_data_dict["user_addresses"] = ExtendedUser.get_user_addresses_from_db_to_cache(Address, self.request.user.user_id)
            # this line get only the default address if exists otherwise will be None
            default_address_obj = ExtendedUser.get_user_addresses_from_db_to_cache(Address, self.request.user.user_id, return_default=True)
            user_data_dict["user_default_address"] = None if default_address_obj == {} else default_address_obj
            # delete the old user_data_dict in cache
            cache.delete(str(id))
            # update cache use the new value
            cache.set(str(self.request.user.user_id), user_data_dict, None)

        # I used this method to call the get_queryset method to get the db object
        self.get_queryset()
        return super().get(request, *args, **kwargs)
        
    def dispatch(self, request, *args, **kwargs):
        # add language system
        url_if_exists = self.apply_language_country_system(request)
        
        if url_if_exists is not None:
            return redirect(url_if_exists)
        
        # in case of pagination and all the element of a page num is deleted
        try:
            if int(request.GET['page']) > self.get_paginator(self.get_queryset(), self.paginate_by).num_pages:
                return redirect(reverse("Users:user-addresses", kwargs={"username":kwargs["username"]}) + f"?page={self.get_paginator(self.get_queryset(), self.paginate_by).num_pages}")
        except:
            pass
        return super().dispatch(request, *args, **kwargs)
        
        
    
    
    def get_queryset(self):
        """
        This method will be called from the get() method due to the multi inheritance of ListView and BookstoreHome.
        This function will search for all user address in the case from cache and will return them.
        Also it will pass a list of those addresses to the objet_list attribute that is responsible for the pagination.

        Returns:
            list: of db object get from cache
        """
        user_addresses_dict = cache.get(str(self.request.user.user_id))
        # get the user addresses data from the cache dict and sort them by the is_default attribute
        user_address_list = []
        # check if the user has a default address
        if user_addresses_dict["user_default_address"] is not None: user_address_list.append(user_addresses_dict["user_default_address"])
        if user_addresses_dict["user_addresses"] != {}:
            for key in user_addresses_dict["user_addresses"].keys():
                user_address_list.append(user_addresses_dict["user_addresses"][str(key)])
            self.object_list = user_address_list
            return user_address_list
        else:
            return {}
    
    def get_template_names(self):
        return ["addresses_list.html",]
    
    def get_context_data(self, **kwargs):
        # here get the context dic of the class
        context_data = super(ListView, self).get_context_data(**kwargs)
        # # add language system context data
        context_data = self.get_language_system_context_data(context_data)
        # get the page default text
        context_data = self.get_page_default_text(context_data, "user_addresses_list")
        context_data = self.get_page_default_text(context_data, "modal_footer_btns_text")
        context_data = self.get_page_default_text(context_data, "modal_update_address")
        context_data = self.get_page_default_text(context_data, "modal_add_address")
        # template base direction (rtl or ltr)
        context_data = self.extend_template_variable(context_data, get_language())
        # page navigator
        context_data.update({"page_navigator":[["BookstoreApp:home_page", _("Home"),],["Users:profile",_("Your account"), self.kwargs["username"]],["Users:user-addresses", _("My addresses"), self.kwargs["username"]],]})
        # return the modified context
        return context_data

class UserAddAddress(CreateView, BookstoreHome):
    form_class = AddressForm
    template_name = "user_add_address.html"
    object = None
    success_url = ""
    
    def get(self, request, *args, **kwargs):
        # if the request come from htmx
        if request.headers.get('HX-Request'):
            """important note, do not user the self.template_name, because it return the "base_arabic.html" template instead of 
            the user_add_address template
            Because this class inherit all functionality of the BookstoreHome, which also its template name
            """
            return render(request, self.get_template_names()[0], context=self.get_context_data())
        return super().get(request, *args, **kwargs)
    
    def get_template_names(self):
        return ["user_add_address.html",]
    
    def dispatch(self, request, *args, **kwargs):
        url_if_exits = self.apply_language_country_system(request)
        if url_if_exits is not None:
            return redirect(url_if_exits)
        # This part commit the save function of the form and return success message
        if request.method == "POST" and self.get_form().is_valid() is True:
            instance = self.get_form().save(commit=False)
            instance.user = self.request.user
            instance.save()
            messages.success(request, _("You have successfully added a new address"))
            return HttpResponse("")
        return super().dispatch(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context_data = super(UserAddAddress, self).get_context_data(**kwargs)
        # add the language system context data
        context_data = self.get_language_system_context_data(context_data)
        context_data = self.get_page_default_text(context_data, "modal_update_address")
        context_data = self.get_page_default_text(context_data, "modal_add_address")
        return context_data
   
class UserUpdateAddress(UpdateView, BookstoreHome):
    form_class = AddressForm
    object = None
    template_name = "user_update_address.html"
    success_url = "/users/"

    def get_object(self):
        return ExtendedUser.get_address_from_cache_or_db(self.request.user.user_id, self.kwargs["address_id"], Address)

    def get(self, request, *args, **kwargs):
        self.object = self.get_object()
        # if the request come from htmx
        if request.headers.get('HX-Request'):
            return render(request, self.get_template_names()[0], context=self.get_context_data())
        return super().get(request, *args, **kwargs)
    
    def get_template_names(self):
        return ["user_update_address.html",]
    
    def dispatch(self, request, *args, **kwargs):
        url_if_exits = self.apply_language_country_system(request)
        if url_if_exits is not None:
            return redirect(url_if_exits)
        # This part commit the save function of the form and return success message
        if request.method == "POST" and self.get_form().is_valid() is True:
            try:
                instance = self.get_form().save(commit=False)
                instance = self.update_the_data_from_form_manually(instance)
                ExtendedUser.update_address_in_cache(instance,self.request.user.user_id)
                messages.success(request, _("""You have successfully updated this address (%(address_obj)s)""") % {'address_obj': self.get_object().recipient_name})
            except Exception as e:
                messages.error(request, _("""Sorry we cannot change this address (%(address_obj)s) to default, due to the following error (%(e)s)""") % {'address_obj': self.get_object().recipient_name, "e":e})
                    
            return HttpResponse("")
        return super().dispatch(request, *args, **kwargs)
    
    
    def update_the_data_from_form_manually(self, form):
        """
        This function will update the data given from the form manually
        """
        address_updated_obj = Address.objects.filter(pk=self.get_object().address_id)
        address_updated_obj.update(recipient_name = form.recipient_name,
            phone_number = form.phone_number,
            country_code = form.country_code,
            address_type = form.address_type,
            address_line1 = form.address_line1,
            address_line2 = form.address_line2,
            admin_area = form.admin_area,
            locality = form.locality,
            postal_code = form.postal_code,
            is_default = form.is_default,
            metadata = form.metadata)
        return address_updated_obj[0]
        
    
    def get_context_data(self, **kwargs):
        context_data = super().get_context_data(**kwargs)
        # # add language system context data
        context_data = self.get_language_system_context_data(context_data)
        context_data = self.get_page_default_text(context_data, "modal_update_address")
        context_data = self.get_page_default_text(context_data, "modal_add_address")
        context_data["address_id"] = self.kwargs["address_id"]
        return context_data

class UserAccountWallet(DetailView, BookstoreHome):
    pass
    
# HTMX views
class MakeAddressAsDefault(BookstoreHome, UpdateView):
    template_name = "make_address_default.html"
    model = Address
    fields = ["is_default",]
    object = None
    success_url = "/users/"

    def dispatch(self, request, *args, **kwargs):
        # add language systemfull_name
        url_if_exists = self.apply_language_country_system(request)
        if url_if_exists is not None:
            return redirect(url_if_exists)
        
        if request.method == "POST":
                try:
                    ExtendedUser.change_default_address(self.get_object(), self.request.user.user_id)
                    messages.success(request, _("""You have successfully changed this address (%(address_obj)s) to default""") % {'address_obj': self.get_object().recipient_name})
                except Exception as e:
                    messages.error(request, _("""Sorry we cannot change this address (%(address_obj)s) to default, due to the following error (%(e)s)""") % {'address_obj': self.get_object().recipient_name, "e":e})
                    
                return redirect("Users:user-addresses", self.request.user.username)
            
        return super().dispatch(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        # here get the context dic of the class
        context_data = super(MakeAddressAsDefault, self).get_context_data(**kwargs)
        # # add language system context data
        context_data = self.get_language_system_context_data(context_data)
        # get the page default text
        context_data = self.get_page_default_text(context_data, "modal_make_user_address_as_default")
        # return the modified context
        context_data["address_id"] = self.kwargs["address_id"]
        return context_data
    

    def get(self, request, *args, **kwargs):
        if request.headers.get("HX-Request"):
            return render(request, "make_address_default.html", context=self.get_context_data())
        return super().get(request, *args, **kwargs)
    
    def get_template_names(self):
        return ["make_address_default.html",]

    def get_object(self):
        return ExtendedUser.get_address_from_cache_or_db(self.request.user.user_id, self.kwargs["address_id"], Address)

class RemoveAddress(BookstoreHome, DeleteView):
    template_name = "remove_address.html"
    model = Address
    object = None
    success_url = "/users/"
    context_object_name = "db_object"

    def dispatch(self, request, *args, **kwargs):
        # add language system
        url_if_exists = self.apply_language_country_system(request)
        if url_if_exists is not None:
            return redirect(url_if_exists)
        
        if request.method == "POST":
            try:
                messages.success(request, _("You have successfully removed this address (%(address)s)") % {"address": self.get_object().recipient_name})
                self.remove_address()
                return redirect(request.headers["Referer"])
            except Exception as e:
                messages.error(request, _("The this address cannot be deleted (%(address)s) due to the following error %(e)s") % {"address": self.get_object().recipient_name, "e":e})
            
        
        return super().dispatch(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        # here get the context dic of the class
        context_data = super(RemoveAddress, self).get_context_data(**kwargs)
        # # add language system context data
        context_data = self.get_language_system_context_data(context_data)
        # get the page default text
        context_data = self.get_page_default_text(context_data, "modal_remove_user_address")
        context_data["db_obj"] = self.get_object()
        # return the modified context
        return context_data
    

    def get(self, request, *args, **kwargs):
        if request.headers.get("HX-Request"):
            self.get_object()
            return render(request, "remove_address.html", context=self.get_context_data())
        return super().get(request, *args, **kwargs)
    

    def remove_address(self):
        # delete the address from db
        address_obj = self.get_object()
        address_obj.delete()
    
    def get_template_names(self):
        return ["remove_address.html",]

    def get_object(self):
        return ExtendedUser.get_address_from_cache_or_db(self.request.user.user_id, self.kwargs["address_id"], Address)
    
class GetAddUserFormFieldData(View):
    actions = None
    """
    This class is used to get some value from the backend to the front using django-htmx
    The goal is to provide to the use the need data to facilitate the add address form
    """
    def get(self, request, *args, **kwargs):
        # Return an empty response to let the dispatch decise which method to run base on self.action
        return HttpResponse("")
    
    def get_user_full_name(self, request):
        if request.headers.get('HX-Request'):
            return HttpResponse(f"{request.user.first_name} {request.user.middle_name} {request.user.last_name}")
        else:
            return HttpResponse("")
        
    def get_from_cache_or_db(self, cache_key=None,generative_cache_key_to_save=None, db_class=None, db_class_key_name=None,
                             db_sub_class=None, related_field_name=None,fields_names_and_values=None, sub_objects_list_name="",cache_timeout=None,dict_object_and_list_of_related_objects=True,):
        """
        - This method will be called when the search inside the cache or DB is needed
        - The function also after searching inside the DB it save the result inside the cache following the following rules
          {'db_class_key_name': object, 'sub_object_list_name': []} or {'db_class_key_name': object}
        The return of that method is a dict that contain the object and the sub objects if the needed or None for un found objects
        """
        if cache_key is None or generative_cache_key_to_save is None or db_class is None or db_class_key_name is None or db_sub_class is None or related_field_name is None or fields_names_and_values is None:
            print("Those field (cache_key, db_class, db_class_key_name, db_sub_class, related_field_nam) of method get_from_cache_or_db() are needed")
            return None
        # search inside the cache if the cache_key exists
        cache_key_data = cache.get(str(cache_key))
        # cache_key not inside the cache
        if cache_key_data is None:
            # Search inside the DB for the cache_key (obj pk) and the sup admin area
            db_obj = db_class.objects.filter(pk=cache_key)
            # check if the db_obj exists
            if db_obj.exists():
                db_obj = db_obj.first()
                # construct the db_obj dict
                db_obj_dict = {str(db_class_key_name): db_obj}
                del db_obj # to save memory
                # check if dict_object_and_list_of_related_objects is True so proceed with the sub data (related data)
                if dict_object_and_list_of_related_objects:
                    # search for the child obj of the parent found obj, then save it inside the list and that list saved in db_obj_dict[str(sub_objects_list_name)]
                    # look up fields to customize the filter method to accept a specific fields name
                    lookup_field = f"{related_field_name}__pk"
                    db_obj_dict[str(sub_objects_list_name)] = [sub_obj for sub_obj in db_sub_class.objects.select_related(related_field_name).filter(**fields_names_and_values)]
                    # save only if the len of db_obj_dict[str(sub_objects_list_name)] > 0
                    if len(db_obj_dict[str(sub_objects_list_name)]) > 0:
                        # delete old caches of that value if exists
                        try: 
                            cache.delete(str(generative_cache_key_to_save))
                            # and add the new data to cache
                            cache.set(str(generative_cache_key_to_save), db_obj_dict, cache_timeout)
                        # add it directly to the cache
                        except: cache.set(str(generative_cache_key_to_save), db_obj_dict, cache_timeout)
                        # return it after save
                    return db_obj_dict
                # only the db_obj need not the sub with it
                else:
                    # remove old data if exists inside the cache and add the new data to evitate conflict
                    try:
                        cache.delete(str(generative_cache_key_to_save))
                        cache.set(str(generative_cache_key_to_save), db_obj_dict, cache_timeout)
                    # if not proceed with saving data
                    except: cache.set(str(generative_cache_key_to_save), db_obj_dict, cache_timeout)
                    return db_obj_dict
                
            else:
                return None
            
        else:
            return cache_key_data

    
    def get_admin_areas_for_selected_country(self, request):
        """
        - This method will return a list to the user for the admin areas for selected country
        - The method will search first inside the cache, if not found the admin area list for specific country code, then will
        search inside the DB, this will be handled by self.get_from_cache_or_db
        - The searched fields preformed inside the DB will permanently saved in cache for feature using, to reduce the 
        usage of the DB
        """
        # check we receive an HX-Request
        if request.headers.get('HX-Request'):
            # get the country code form the request of type POST
            country_code = request.POST.get('country_code')
            # if the country code is not specified yet close the function
            if country_code == "": return HttpResponse("""<li>- - -</li>""")

            # search inside the cache or Db if the country data exists
            country_data = self.get_from_cache_or_db(country_code, country_code, Country, "country_obj", AdminArea, related_field_name="country",sub_objects_list_name="admin_areas", fields_names_and_values={"country__pk":country_code, "aa_type__aat_level":1})
            # country data inside the cache or db
            if country_data is not None:
                response = """"""
                if len(country_data["admin_areas"]) > 0:
                    for admin_area_obj in country_data["admin_areas"]:
                        response += f"""<li data-value="{admin_area_obj.pk}">{admin_area_obj}</li>"""
                    # turn the response
                    return HttpResponse(response)
                # if the is no admin area for selected country
                else: return HttpResponse(f"""<li data-value="">{_("No admin area found for the selected country")}</li>""")
                # the user try to miss with the data value
            else:
                return HttpResponse("""<li data-value="">- - -</li>""")
            
        return HttpResponse("")
    
    def get_localites_for_selected_admin_area(self, request):
        """
        - This method will return a list to the user for the localites for admin areas
        - The method will search first inside the cache, if not found the localites list for specific admin areas, then will
        search inside the DB using method , this will be handled by self.get_from_cache_or_db
        - The searched fields preformed inside the DB will permanently saved in cache for feature using, to reduce the 
        usage of the DB
        """
        if request.headers.get('HX-Request'):
            country_code =  request.POST.get('country_code')
            admin_area_pk = request.POST.get('admin_area')
            # if the country code and the admin area is not specified yet close the function
            if country_code == "" or admin_area_pk == "": return HttpResponse("""<li data-value="">- - -</li>""")

            get_all_localities_that_belongs_to_admin_area = self.get_from_cache_or_db(admin_area_pk,f"{country_code}-{admin_area_pk}", AdminArea, "admin_area", AdminArea, related_field_name="aa_parent",sub_objects_list_name="localites", fields_names_and_values={"country__pk":country_code,"aa_parent__pk":admin_area_pk, "aa_type__aat_level":3})
            # locality data inside the cache or db
            if get_all_localities_that_belongs_to_admin_area is not None:
                response = """"""
                if len(get_all_localities_that_belongs_to_admin_area["localites"]) > 0:
                    for locality in get_all_localities_that_belongs_to_admin_area["localites"]:
                        response += f"""<li data-value="{locality.pk}">{locality}</li>"""
                    # turn the response
                    return HttpResponse(response)
                # if the is no localites for selected admin_area
                else: return HttpResponse(f"""<li data-value="">{_("No locality found for the selected admin area")}</li>""")
                # the user try to miss with the data value
            else:
                return HttpResponse("""<li data-value="">- - -</li>""")
            
    def search_locality(self, request):
        """
        The gaol if this method is to filter out from the AdminArea table the locality areas that have a self foreign key
        to a parent area

        Also if the sub admin areas (locality) are many, the user can also search for his locality

        Args:
            request (HTTPRequest): The request comes from the django templated

        Returns:
            (HTTPResponse): the response html to be displayed on the form
        """
        if request.headers.get('HX-Request'):
            # the admin area that the user previously select from the admin_area field
            admin_area_pk = request.POST.get('admin_area')
            # the locality tha the user search inside the locality search field
            search_locality_name = request.POST.get('locality-search')
            if admin_area_pk != "":
                response = """"""
                get_all_localities_that_belongs_to_admin_area = AdminArea.objects.filter(aa_parent__pk=admin_area_pk)
                if len(get_all_localities_that_belongs_to_admin_area) > 0:
                    if search_locality_name != "":
                        user_filtered_locality = get_all_localities_that_belongs_to_admin_area.filter(aa_name__istartswith = search_locality_name)
                        if len(user_filtered_locality) > 0:
                            for locality in user_filtered_locality:
                                response += f"""<li data-value="{locality.pk}">{locality}</li>"""
                        else: response = f"""<li>{_("No admin area founded")}</li>"""

                    else:
                        for locality in get_all_localities_that_belongs_to_admin_area:
                            response += f"""<li data-value="{locality.pk}">{locality}</li>"""
                else: response = f"""<li >{_("No locality found for the selected admin area")}</li>"""
                return HttpResponse(response)
            else:
                return HttpResponse("<li> - - - - </li>")
        else:
            return HttpResponse("")

    def get_user_phone_number(self, request):
        if request.headers.get('HX-Request'):
            return HttpResponse(f"{self.request.user.phone_number}")
        else:
            return HttpResponse("")

    

    def dispatch(self, request, *args, **kwargs):
        # 1. Normalize the method (e.g., 'get')
        method = request.method.lower()
        
        # 2. Check if we have a mapping for this method in 'actions'
        if self.actions and method in self.actions:
            handler_name = self.actions[method]
            handler = getattr(self, handler_name, None)
            
            if handler:
                # Execute the custom method and RETURN the response immediately
                return handler(request, *args, **kwargs)
        
        # 3. Fallback to standard Django behavior if no action is defined
        return super().dispatch(request, *args, **kwargs)

    

class UserSignup(FormView, BookstoreHome, SuccessMessageMixin):
    form_class = NewUserCreationForm
    template_name = "user_signup.html"
    success_url = "/"
    object = None
    
    def dispatch(self, request, *args, **kwargs):
        url_if_exits = self.apply_language_country_system(request)
        if url_if_exits is not None:
            return redirect(url_if_exits)
        return super().dispatch(request, *args, **kwargs)
    
    def get_template_names(self):
        return ["user_signup.html",]
    
    def get_signup_page_default_text(self, context_data):
        page_name = "signup"
        # first get the context data from cache if exists
        get_context_data_from_cache = cache.get(f"{page_name}_text")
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
            get_context_data_from_db = DefaultTextInWebpage.objects.filter(wpn__wpn_name=page_name).select_related("wpn")
            # check if the data page containing the context data
            if get_context_data_from_db.exists():
                context_data_dict = {}
                for text in get_context_data_from_db:
                    context_data_dict[text.dtw_title] = text
                # add the context data to context_data dictionary
                context_data.update(context_data_dict)
                # add the context data to cache
                cache.set(f"{page_name}_text", context_data_dict, None)
                
                return context_data
            else:
                # if the data page containing the context data does not exists in db
                # raise a 404 error
                raise Http404(_("Page not found"))
    
    def get_context_data(self, **kwargs):
        context_data = super().get_context_data(**kwargs)
        # add the language system context data
        context_data = self.get_language_system_context_data(context_data)
        # add the top navbar text
        context_data = self.page_text.get_all_navbar_text(context_data)
        # extend variable
        context_data = self.extend_template_variable(context_data, get_language())
        # add the signup page context data
        context_data = self.get_signup_page_default_text(context_data)
        # page navigator
        context_data.update({"page_navigator":[["BookstoreApp:home_page", _("Home"),],["Users:signup",_("Signup")],]})
        # return the context data dictionary
        return context_data
    
    def get_success_url(self):
        return reverse(f"Users:email-verification-otp", args=(self.request.session['username'],))
    
    def form_valid(self, form):
        new_user = form.save(commit=False)
        # here check if the user select to per a vip
        if form.cleaned_data["vip_reader"] == "1":
            new_user.is_client_vip = True
        # Not vip
        else:
            new_user.is_client_vip =  False
        # pass the field agree_to_policy from django UserCreationForm to the user DB model
        new_user.is_have_read_policy = form.cleaned_data["agree_to_policy"]
        # at the beginning we will make the is_have_active_phone and is_have_active_email False, until the user verify them using otp verification
        new_user.is_have_active_phone = False
        new_user.is_have_active_email = False
        new_user.is_active = False
        self.request.session['username'] = new_user.username
        self.request.session['user_email'] = new_user.email
        form.save(commit=True)
        messages.success(self.request, _("""Congratulations %(user)s you have successfully created your account.
        You account now is not active.
        To activate it you should verify you e-mail, so we have sent to your e-mail an OTP for verification""") % {'user': f"{new_user.first_name} {new_user.last_name}"})
        self.object = new_user
        return super().form_valid(form)
    
class AccessAndSecurityMiddlePage(BookstoreHome):
    template_name = "verify_account_using_password.html"
    # success_url = ""
    # form_class = None
    object = None
    displayed_selected_language = None
    
    def dispatch(self, request, *args, **kwargs):
        # do some verification
        get_user_cache = cache.get(f"{request.user.user_id}")
        get_access_and_security_verified = cache.get(f"{request.user.user_id}_access_and_security_verified")
        if get_access_and_security_verified == True and get_access_and_security_verified != None:
            return redirect("Users:profile", username=kwargs["username"])
        if request.method == "POST":
            username = kwargs['username']
            password = request.POST["password"]
            if get_user_cache['user_object'].check_password(password):
                get_access_and_security_verified = True
                cache.set(f"{request.user.user_id}_access_and_security_verified", get_access_and_security_verified, 10*60)
                return redirect("Users:access-and-security", username=username)
            else:
                messages.error(request,  f"""{_("Password not correct.")}\n{_("Try again")}""")
                return redirect("Users:access-and-security-verify", username=username)
        # apply the language country system if the request is not a POST (GET)
        else:
            url_if_exists = self.apply_language_country_system(request)
            if url_if_exists is not None:
                return redirect(url_if_exists)
        return super().dispatch(request, *args, **kwargs)
    
    def get_template_names(self):
        return ["verify_account_using_password.html"]
    
    def get_context_data(self, **kwargs):
        context_data = super().get_context_data(**kwargs)
        context_data = self.extend_template_variable(context_data, get_language())
        return context_data
    
class AccessAndSecurity(BookstoreHome, DetailView):
    template_name = "access_and_security.html"
    model = ExtendedUser
    displayed_selected_language = None
    object = None
    
    def dispatch(self, request, *args, **kwargs):
        # apply the country language system
        url_if_exists = self.apply_language_country_system(request)
        if url_if_exists is not None:
            return redirect(url_if_exists)
        # check that the user is authorized to access
        get_access_and_security_verified = cache.get(f"{request.user.user_id}_access_and_security_verified")
        if get_access_and_security_verified == False or get_access_and_security_verified == None:
            return redirect("Users:access-and-security-verify", kwargs["username"])
        return super().dispatch(request, *args, **kwargs)
    def get_template_names(self):
        return ["access_and_security.html",]
    
    def get_object(self):
        return cache.get(f"{self.request.user.user_id}")["user_object"]
            
    def get_context_data(self, **kwargs):
        context_data = super().get_context_data(**kwargs)
        context_data = self.get_language_system_context_data(context_data)
        context_data = self.get_page_default_text(context_data, "access_and_security")
        # template base direction (rtl or ltr)
        context_data = self.extend_template_variable(context_data, get_language())
        # page navigator
        context_data.update({"page_navigator":[["BookstoreApp:home_page", _("Home"),],["Users:profile",_("Your account"), self.kwargs["username"]],["Users:access-and-security", _("Access and security"), self.kwargs["username"]],]})
        # data to be displayed
        context_data["user_data"] = self.get_object()
        
        return context_data
        
        
class ForgetPasswordEmailPhone(BookstoreHome):
    template_name = "forget_password_email_phone.html"
    
    def dispatch(self, request, *args, **kwargs):
        if request.method == "POST":
            email_phone = request.POST["email-or-phone"]
            # if user enter his email
            if re.search("^\S+@\S+\.\S+$", email_phone):
                user = get_user_model().objects.filter(email=email_phone)
                if user.exists():
                    messages.success(request, _("We have successfully sent an OTP to your email"))
                    request.session["forget-password-to-email"] = True
                    return redirect("Users:forget-password-otp-verification", user.first().username)
                else:
                    messages.error(request, _("The email or phone number not exists"))
                    
                    return redirect("Users:forget-password")
            # user enter his phone number
            else:
                user = get_user_model().objects.filter(phone_number=email_phone)
                if user.exists():
                    if user.first().is_have_active_phone:
                        request.session["forget-password-to-email"] = False
                        messages.success(request, _("We have successfully sent an OTP via SMS your phone"))
                        return redirect("Users:forget-password-otp-verification", user.first().username)
                    else:
                        messages.error(request,  _("This phone number is not active, you cannot  use it"))
                        return redirect("Users:forget-password")
                else:
                    messages.error(request, _("The email or phone number not exists"))
                    return redirect("Users:forget-password")
        else:
            # apply language country system
            url_if_exists = self.apply_language_country_system(request)
            if url_if_exists is not None:
                return redirect(url_if_exists)
        return super().dispatch(request, *args, **kwargs)
    
    def get_template_names(self):
        return ["forget_password_email_phone.html",]
    
    def get_context_data(self, **kwargs):
        context_data = super().get_context_data(**kwargs)
        context_data = self.extend_template_variable(context_data, get_language())
        return context_data
    
class ChangeForgottenPassword(BookstoreHome, UpdateView):
    template_name = "change_forgotten_password.html"
    form_class =  ChangeForgottenPasswordForm
    success_url = "/users/login/"
    object = None
    
    def dispatch(self, request, *args, **kwargs):
        # pass the  username to the username attribute
        self.username = kwargs["username"]
        # if user not verified using otp
        if request.method == "GET":
            if not request.session[f"{kwargs['username']}_verification_otp_status"]:
                return redirect("Users:forget-password")
                
                
        return super().dispatch(request, *args, **kwargs)
    
    def get_template_names(self):
        return ["change_forgotten_password.html",]
    
    def get_queryset(self):
        q = super().get_queryset()
        return q
    
    def get_object(self):
        return get_object_or_404(get_user_model(), username__exact=self.kwargs["username"])
    
    def get_context_data(self, **kwargs):
        context_data = super().get_context_data(**kwargs)
        context_data = self.extend_template_variable(context_data, get_language())
        context_data['username_1'] = self.username
        return context_data
    
    def form_valid(self, form):
        new_password = form.save(commit=False)
        new_password.set_password(form.cleaned_data["password"])
        new_password.save()
        messages.success(self.request, _("Password has been changed successfully."))
        del self.request.session[f"{self.kwargs['username']}_verification_otp_status"]
        return super().form_valid(form)
    
class UserChangePassword(BookstoreHome, PasswordChangeView):
    template_name = "change_password.html"
    form_class = UserChangePasswordForm
    object = None
    displayed_selected_language = None
    
    def dispatch(self, request, *args, **kwargs):
        get_access_and_security_verified = cache.get(f"{request.user.user_id}_access_and_security_verified")
        if get_access_and_security_verified == False or get_access_and_security_verified == None:
            return redirect("Users:access-and-security-verify", kwargs["username"])
        if not request.method == "POST":
            # apply language country system
            url_if_exists = self.apply_language_country_system(request)
            if url_if_exists is not None:
                return redirect(url_if_exists)
        return super().dispatch(request, *args, **kwargs)
    
    
    def get_template_names(self):
        return ["change_password.html",]
    
    def get_context_data(self, **kwargs):
        context_data = super().get_context_data(**kwargs)
        context_data = self.extend_template_variable(context_data, get_language())
        return context_data
    
    def get_success_url(self):
        messages.success(self.request, _("Password has been changed successfully"))
        return reverse("Users:profile", args=(self.kwargs["username"],))
    
    
class ChangeAccountHolderName(BookstoreHome, UpdateView):
    template_name = "change_account_holder_name.html"
    form_class = ChangeAccountHolderNameForm
    object = None
    displayed_selected_language = None
    
    
    def dispatch(self, request, *args, **kwargs):
        get_access_and_security_verified = cache.get(f"{request.user.user_id}_access_and_security_verified")
        if get_access_and_security_verified == False or get_access_and_security_verified == None:
            return redirect("Users:access-and-security-verify", kwargs["username"])
        if not request.method == "POST":
            # apply language country system
            url_if_exists = self.apply_language_country_system(request)
            if url_if_exists is not None:
                return redirect(url_if_exists)
        
        return super().dispatch(request, *args, **kwargs)
    
    
    def get_template_names(self):
        return ["change_account_holder_name.html"]
    
    def get_object(self):
        return cache.get(f"{self.request.user.user_id}")["user_object"]
    
    def form_valid(self, form):
        user_obj = form.save(commit=True)
        user_data_cache = cache.get(f"{self.request.user.user_id}")
        user_data_cache["user_object"] = user_obj
        return super().form_valid(form)
    
    def get_context_data(self, **kwargs):
        context_data = super().get_context_data(**kwargs)
        context_data = self.get_language_system_context_data(context_data)
        context_data = self.extend_template_variable(context_data, get_language())
        context_data = self.get_page_default_text(context_data, "change_account_holder_name_page")
        # page navigator
        context_data.update({"page_navigator":[["BookstoreApp:home_page", _("Home"),],["Users:profile",_("Your account"), self.kwargs["username"]],["Users:access-and-security", _("Access and security"), self.kwargs["username"]],["Users:access-and-security-change-name", _("Change your name"), self.kwargs["username"]]]})
        
        return context_data
    
    def get_success_url(self):
        messages.success(self.request, _("The name of this account holder has been changed successfully"))
        return reverse("Users:access-and-security", args=(self.kwargs["username"],))
    
    
class ChangeUsername(BookstoreHome, UpdateView):
    template_name = "change_username.html"
    form_class = ChangeUsernameForm
    object = None
    displayed_selected_language = None
    
    
    def dispatch(self, request, *args, **kwargs):
        get_access_and_security_verified = cache.get(f"{request.user.user_id}_access_and_security_verified")
        if get_access_and_security_verified == False or get_access_and_security_verified == None:
            return redirect("Users:access-and-security-verify", kwargs["username"])
        if not request.method == "POST":
            # apply language country system
            url_if_exists = self.apply_language_country_system(request)
            if url_if_exists is not None:
                return redirect(url_if_exists)
        
        return super().dispatch(request, *args, **kwargs)
    
    
    def get_template_names(self):
        return ["change_username.html"]
    
    def get_object(self):
        return cache.get(f"{self.request.user.user_id}")["user_object"]
    
    def form_valid(self, form):
        user_obj = form.save(commit=True)
        # to update the user object in cache
        user_data_cache = cache.get(f"{self.request.user.user_id}")
        user_data_cache["user_object"] = user_obj
        cache.set(f"{self.request.user.user_id}", user_data_cache, None)
        # update the username if the dispatcher
        self.kwargs["username"] = form.cleaned_data["username"]
        return super().form_valid(form)
    
    def get_context_data(self, **kwargs):
        context_data = super().get_context_data(**kwargs)
        context_data = self.get_language_system_context_data(context_data)
        context_data = self.extend_template_variable(context_data, get_language())
        context_data = self.get_page_default_text(context_data, "user_change_username_page")
        # page navigator
        context_data.update({"page_navigator":[["BookstoreApp:home_page", _("Home"),],["Users:profile",_("Your account"), self.kwargs["username"]],["Users:access-and-security", _("Access and security"), self.kwargs["username"]],["Users:access-and-security-change-username", _("Change your username"), self.kwargs["username"]]]})
        
        return context_data
    
    def get_success_url(self):
        messages.success(self.request, _("The name of this account holder has been changed successfully"))
        return reverse("Users:access-and-security", args=(self.kwargs["username"],))

    
class ChangeEmail(BookstoreHome, UpdateView):
    form_class = ChangeEmailForm
    object = None
    displayed_selected_language = None
    
    
    def dispatch(self, request, *args, **kwargs):
        get_access_and_security_verified = cache.get(f"{request.user.user_id}_access_and_security_verified")
        if get_access_and_security_verified == False or get_access_and_security_verified == None:
            return redirect("Users:access-and-security-verify", kwargs["username"])
        if not request.method == "POST":
            # apply language country system
            url_if_exists = self.apply_language_country_system(request)
            if url_if_exists is not None:
                return redirect(url_if_exists)
            
        if not request.user.is_active:
            return redirect("Users:email-verification-otp", kwargs["username"])
        
        return super().dispatch(request, *args, **kwargs)
    
    
    def get_template_names(self):
        return ["change_email.html"]
    
    def get_object(self):
        return cache.get(f"{self.request.user.user_id}")["user_object"]
    
    def form_valid(self, form):
        user_obj = form.save(commit=True)
        user_data_cache = cache.get(f"{self.request.user.user_id}")
        user_obj.is_active = False
        user_obj.save()
        user_data_cache["user_object"] = user_obj
        cache.set(f"{self.request.user.user_id}", user_data_cache, None)
        send_otp_to_email_or_phone_when_user_ask(user_obj, 2)
        return super().form_valid(form)
    
    def get_context_data(self, **kwargs):
        context_data = super().get_context_data(**kwargs)
        context_data = self.get_language_system_context_data(context_data)
        context_data = self.extend_template_variable(context_data, get_language())
        context_data = self.get_page_default_text(context_data, "user_change_email_page")
        # page navigator
        context_data.update({"page_navigator":[["BookstoreApp:home_page", _("Home"),],["Users:profile",_("Your account"), self.kwargs["username"]],["Users:access-and-security", _("Access and security"), self.kwargs["username"]],["Users:access-and-security-change-email", _("Change your email"), self.kwargs["username"]]]})
        
        return context_data
    
    def get_success_url(self):
        messages.success(self.request, _("""
                                         You have successfully changed you e-mail.
                                         You have to verify it to make it active, so we have sent to your email an OTP
                                         """))
        return reverse(f"Users:email-verification-otp", args=(self.kwargs['username'],))
    

class ChangePhoneNumber(BookstoreHome, UpdateView):
    form_class = ChangePhoneNumberForm
    object = None
    displayed_selected_language = None
    
    
    def dispatch(self, request, *args, **kwargs):
        get_access_and_security_verified = cache.get(f"{request.user.user_id}_access_and_security_verified")
        if get_access_and_security_verified == False or get_access_and_security_verified == None:
            return redirect("Users:access-and-security-verify", kwargs["username"])
        if not request.method == "POST":
            # apply language country system
            url_if_exists = self.apply_language_country_system(request)
            if url_if_exists is not None:
                return redirect(url_if_exists)
            
        if not request.user.is_active:
            return redirect("Users:email-verification-otp", kwargs["username"])
        
        return super().dispatch(request, *args, **kwargs)
    
    
    def get_template_names(self):
        return ["change_phone_number.html"]
    
    def get_object(self):
        return cache.get(f"{self.request.user.user_id}")["user_object"]
    
    def form_valid(self, form):
        user_obj = form.save(commit=True)
        user_data_cache = cache.get(f"{self.request.user.user_id}")
        user_obj.is_have_active_phone = False
        user_obj.save()
        user_data_cache["user_object"] = user_obj
        cache.set(f"{self.request.user.user_id}", user_data_cache, None)
        return super().form_valid(form)
    
    def get_context_data(self, **kwargs):
        context_data = super().get_context_data(**kwargs)
        context_data = self.get_language_system_context_data(context_data)
        context_data = self.extend_template_variable(context_data, get_language())
        context_data = self.get_page_default_text(context_data, "user_change_phone_number_page")
        # page navigator
        context_data.update({"page_navigator":[["BookstoreApp:home_page", _("Home"),],["Users:profile",_("Your account"), self.kwargs["username"]],["Users:access-and-security", _("Access and security"), self.kwargs["username"]],["Users:access-and-security-change-email", _("Change your phone number"), self.kwargs["username"]]]})
        
        return context_data
    
    def get_success_url(self):
        messages.success(self.request, _("""
                                         You have successfully changed you e-mail.
                                         You have to verify it to make it active, so we have sent to your email an OTP
                                         """))
        # check if there is an old otp for this user for phone activation
        cache_key = f"otp_{self.request.user.username}_for_phone_activation"
        otp_hole_data = cache.get(cache_key)
        # if is not empty
        if otp_hole_data is not None:
            # update the otp verifications instance if on hold
            get_otp_verification_obj  = OTPVerifications.objects.get(otp_secret_key_id=otp_hole_data["otp_verifications_instance"].otp_secret_key_id)
            if get_otp_verification_obj.otp_status == "hold":
                get_otp_verification_obj.otp_status = "cancelled"
                get_otp_verification_obj.save()
            # send otp to user phone using the same otp expiration interval
            send_otp_to_email_or_phone_when_user_ask(cache.get(f"{self.request.user.user_id}")["user_object"], otp_hole_data["otp_data"]["interval"], for_email_confirmation=False, for_phone_confirmation=True, cache_custom_key=cache_key)
            # delete the cache
            cache.delete(cache_key)
        else:
            send_otp_to_email_or_phone_when_user_ask(cache.get(f"{self.request.user.user_id}")["user_object"], 2, for_email_confirmation=False, for_phone_confirmation=True, cache_custom_key=cache_key)
        return reverse("Users:phone-number-otp-verification")
    
    

    
    
    
    
    
    
    
# the page of verification of the otp           
#using cache

def apply_language_country_system_for_function_views(request):
    language_system = CountryLanguage()
    # get the selected country
    selected_country = language_system.get_user_selected_country(request)
    # get selected language
    displayed_selected_language = language_system.get_user_selected_language(request)
    # get the user multi-use data from cache
    user_data = language_system.get_current_user_data_from_cache(request)
    # check if the can language is not none
    if displayed_selected_language is not None:
        # check if the language is arabic
        if displayed_selected_language.language_code[0:2] == "ar":
            # change the template to arabic
            template_name = 'base_arabic.html'
            return (template_name, selected_country, displayed_selected_language, user_data)
        # check if the user selected language is not activated in the i18n
        if get_language() != displayed_selected_language.language_code[0:2]:
            # update the page url
            url = request.META.get('PATH_INFO').replace(get_language(),displayed_selected_language.language_code[0:2])
            # activate the user selected language
            activate(displayed_selected_language.language_code[0:2])
            return url

def forget_password_otp(request, username):
    # apply language country system on this function view
    language = BookstoreHome()
    language.called_from_function_view = True
    # check if the current site page language is the one selected from user
    url_if_exists = language.dispatch(request=request)
    if url_if_exists is not None:
        return redirect(url_if_exists, username)
    # get the context data fro translation
    context_data = language.get_context_data()
    # get the base template rtl or ltr
    context_data = language.extend_template_variable(context_data, get_language()[0:2])
    otp_hole_data = cache.get(f"otp_{username}_for_forget_password")
    if otp_hole_data != None:
        otp_data = otp_hole_data["otp_data"]
        user = otp_hole_data["user"]
        
        if request.method == "POST":
            # to update them
            otp_secret_key = otp_data['secret_key']
            otp_valid_til = otp_data['valid_til']
            otp_interval = otp_data['interval']
            otp_entered_by_user = request.POST.get("forget_password_verification_otp")
            
            if otp_secret_key and otp_valid_til is not None:
                valid_date = datetime.fromisoformat(otp_valid_til)
                if valid_date > datetime.now():
                    totp = pyotp.TOTP(otp_secret_key, interval=otp_interval*60)
                    if totp.verify(otp_entered_by_user):
                        otp_verifications_instance = otp_hole_data["otp_verifications_instance"]
                        OTPVerifications.objects.filter(otp_secret_key_id=otp_verifications_instance.otp_secret_key_id).update(otp_verified_at=timezone.now(), otp_status="confirmed")
                        cache.delete(f"otp_{username}_for_forget_password")
                        request.session[f"{username}_verification_otp_status"] = True
                        messages.success(request, _("Verification success, now you can change your password"))
                        del otp_interval, otp_secret_key, otp_valid_til 
                        return redirect("Users:change-forgotten-password", username)
                    else:
                        messages.error(request, _("""
                                                  Invalid OTP.
                                                  Try agin
                                                  """))
                        return redirect("Users:forget-password-otp-verification", username)
                else:
                    # update the OTPVerifications DB model
                    otp_verifications_instance = otp_hole_data["otp_verifications_instance"]
                    # otp_verified_at=None, otp_status="expired"
                    OTPVerifications.objects.filter(otp_secret_key_id=otp_verifications_instance.otp_secret_key_id).update(otp_verified_at=None, otp_status="expired")
                    new_cache = {
                    'user': user,
                    'otp_data': otp_data,
                    "otp_verifications_instance": otp_verifications_instance,
                    }
                    cache.set(f"otp_{username}_for_forget_password",new_cache, timeout=None)
                    messages.error(request, _("The OTP has expired"))
                    return redirect("Users:forget-password-otp-verification", username)
            else:
                # update the OTPVerifications DB model
                otp_verifications_instance = otp_hole_data["otp_verifications_instance"]
                # otp_verified_at=None, otp_status="expired"
                OTPVerifications.objects.filter(otp_secret_key_id=otp_verifications_instance.otp_secret_key_id).update(otp_verified_at=None, otp_status="error_session")
                new_cache = {
                    'user': user,
                    'otp_data': None,
                    "otp_verifications_instance": otp_verifications_instance,
                }
                cache.set(f"otp_{username}_for_forget_password",new_cache, timeout=None)
                messages.error(request, _("Invalid session OTP"))
                return redirect("Users:forget-password-otp-verification", username)
        else:
            if otp_data is not None:
                time = datetime.fromisoformat(otp_data['valid_til'])
                time = time - datetime.now()
                time = str(time)[2:7]
                context_data["otp_sent_to_email"] = request.session["forget-password-to-email"]
                context_data.update({'username_1':username, 'interval':f"{time}"})
                return render(request, "forget_password.html", context_data)
            else:
                context_data["otp_sent_to_email"] = request.session["forget-password-to-email"]
                context_data.update({'username_1':username, 'interval':f"00:00"})
                return render(request, "forget_password.html", context_data)
    # this user name the  otp_data is None
    else:
        user = get_user_model().objects.get(username=username)
        context_data["otp_sent_to_email"] = request.session["forget-password-to-email"]
        # to send by email
        if request.session["forget-password-to-email"]:
            send_otp_to_email_or_phone_when_user_ask(user, 2, for_email_confirmation=False, for_forget_password=True, send_by_email=True)
            messages.success(request, _("We have successfully sent an OTP to your email"))
        # send by phone
        else:
            send_otp_to_email_or_phone_when_user_ask(user, 2, for_email_confirmation=False, for_forget_password=True, send_by_email=True)
            messages.success(request, _("We have successfully sent an OTP via SMS your phone"))
            
        otp_data = cache.get(f"otp_{username}_for_forget_password")['otp_data']
        time = datetime.fromisoformat(otp_data['valid_til'])
        time = time - datetime.now()
        time = str(time)[2:7]
        context_data.update({'username_1':username, 'interval':f"{time}"})
        return render(request, "forget_password.html", context_data)

def forget_password_resend_otp(request, username):
    if request.method == "GET":
        if cache.get(f"otp_{username}_for_forget_password") != None:
            otp_hole_data = cache.get(f"otp_{username}_for_forget_password")
            user = otp_hole_data['user']
            otp_old_data = otp_hole_data['otp_data']
            otp_verifications_instance = otp_hole_data["otp_verifications_instance"]
            if otp_verifications_instance.otp_status == "hold":
                OTPVerifications.objects.filter(otp_secret_key_id=otp_verifications_instance.otp_secret_key_id).update(otp_verified_at=None, otp_status="cancelled")
            interval = otp_old_data['interval']
            cache.delete(f"otp_{username}_for_forget_password")
            if request.session['forget-password-to-email']:
                send_otp_to_email_or_phone_when_user_ask(user, interval, for_email_confirmation=False, for_forget_password=True,send_by_email=True)
                messages.success(request, _("We have sent a new OTP to your email."))
            else:
                send_otp_to_email_or_phone_when_user_ask(user, interval, for_email_confirmation=False, for_forget_password=True,send_by_email=False)
                messages.success(request, _("We have sent a new OTP to your phone number."))
            return redirect("Users:forget-password-otp-verification", username)
        else:
            return redirect("Users:forget-password-otp-verification", username)
        
def verify_user_email_with_otp(request, username):
    # apply language country system on this function view
    language = BookstoreHome()
    language.called_from_function_view = True
    # check if the current site page language is the one selected from user
    url_if_exists = language.dispatch(request=request)
    if url_if_exists is not None:
        return redirect(url_if_exists, username)
    # get the context data fro translation
    context_data = language.get_context_data()
    # get the base template rtl or ltr
    context_data = language.extend_template_variable(context_data, get_language()[0:2])
    # get the otp hole data from cache
    otp_hole_data = cache.get(f"otp_{username}")
    if otp_hole_data != None:
        otp_data = otp_hole_data["otp_data"]
        user = otp_hole_data["user"]
        
        if request.method == "POST":
            # to update them
            otp_secret_key = otp_data['secret_key']
            otp_valid_til = otp_data['valid_til']
            otp_interval = otp_data['interval']
            otp_entered_by_user = request.POST.get("email_verify_otp")
            
            if otp_secret_key and otp_valid_til is not None:
                valid_date = datetime.fromisoformat(otp_valid_til)
                if valid_date > datetime.now():
                    totp = pyotp.TOTP(otp_secret_key, interval=otp_interval*60)
                    if totp.verify(otp_entered_by_user):
                        user.is_have_active_email = True
                        user.is_active = True
                        user.save()
                        otp_verifications_instance = otp_hole_data["otp_verifications_instance"]
                        OTPVerifications.objects.filter(otp_secret_key_id=otp_verifications_instance.otp_secret_key_id).update(otp_verified_at=timezone.now(), otp_status="confirmed")
                        cache.delete(f"otp_{user.username}")
                        messages.success(request, _("Your have successfully verified your email"))
                        del otp_interval, otp_secret_key, otp_valid_til 
                        return redirect("Users:login")
                    else:
                        messages.error(request, _("""
                                                  Invalid OTP.
                                                  Try agin
                                                  """))
                        return redirect("Users:email-verification-otp", username)
                else:
                    # update the OTPVerifications DB model
                    otp_verifications_instance = otp_hole_data["otp_verifications_instance"]
                    # otp_verified_at=None, otp_status="expired"
                    OTPVerifications.objects.filter(otp_secret_key_id=otp_verifications_instance.otp_secret_key_id).update(otp_verified_at=None, otp_status="expired")
                    new_cache = {
                    'user': user,
                    'otp_data': otp_data,
                    "otp_verifications_instance" : otp_verifications_instance,
                    }
                    cache.set(f"otp_{user.username}",new_cache, timeout=None)
                    messages.error(request, _("The OTP has expired"))
                    return redirect("Users:email-verification-otp", username)
            else:
                # update the OTPVerifications DB model
                otp_verifications_instance = otp_hole_data["otp_verifications_instance"]
                # otp_verified_at=None, otp_status="expired"
                OTPVerifications.objects.filter(otp_secret_key_id=otp_verifications_instance.otp_secret_key_id).update(otp_verified_at=None, otp_status="error_session")
                new_cache = {
                    'user': user,
                    'otp_data': None,
                    "otp_verifications_instance" : otp_verifications_instance,
                }
                cache.set(f"otp_{user.username}",new_cache, timeout=None)
                messages.error(request, _("Invalid session OTP"))
                return redirect("Users:email-verification-otp", username)
        else:
            if otp_data is not None:
                time = datetime.fromisoformat(otp_data['valid_til'])
                time = time - datetime.now()
                time = str(time)[2:7]
                context_data.update({'username_1':username, 'interval':f"{time}"})
                return render(request, "email_verification_otp.html", context_data)
            else:
                context_data.update({'username_1':username, 'interval':f"00:00"})
                return render(request, "email_verification_otp.html", context_data)
    # this user name the  otp_data is None
    else:
        # if the user is already verified his account
        user = get_user_model().objects.get(username=username)
        if user.is_active:
            del otp_data, user
            return redirect("Users:login")
        # if the user did not activate the account
        else:
            send_otp_to_email_or_phone_when_user_ask(user, 2)
            messages.success(request,_("We have sent a new OTP to your email."))
            otp_data = cache.get(f"otp_{username}")['otp_data']
            time = datetime.fromisoformat(otp_data['valid_til'])
            time = time - datetime.now()
            time = str(time)[2:7]
            context_data.update({'username_1':username, 'interval':f"{time}"})
            return render(request, "email_verification_otp.html", context_data)
    
# using cache      
def resend_otp_email_verification(request, username):
    if request.method == "GET":
        if cache.get(f"otp_{username}") != None:
            otp_hole_data = cache.get(f"otp_{username}")
            user = otp_hole_data['user']
            otp_verifications_instance = otp_hole_data["otp_verifications_instance"]
            otp_old_data = otp_hole_data['otp_data']
            interval = otp_old_data['interval']
            # make the old otp verifications instance status to cancelled only if the old otp was hold
            if otp_verifications_instance.otp_status == "hold":
                OTPVerifications.objects.filter(otp_secret_key_id=otp_verifications_instance.otp_secret_key_id).update(otp_verified_at=None, otp_status="cancelled")
            # delete the old otp data from cache
            cache.delete(f"otp_{username}")
            send_otp_to_email_or_phone_when_user_ask(user, interval)
            messages.success(request, _("We have sent a new OTP to your email."))
            return redirect("Users:email-verification-otp", username)
        else:
            return redirect("Users:login")
    
# Using cache    
def verify_with_another_email(request, username):
    # apply language country system on this function view
    language = BookstoreHome()
    language.called_from_function_view = True
    # check if the current site page language is the one selected from user
    url_if_exists = language.dispatch(request=request)
    if url_if_exists is not None:
        return redirect(url_if_exists, username)
    # get the context data fro translation
    context_data = language.get_context_data()
    # get the base template rtl or ltr
    context_data = language.extend_template_variable(context_data, get_language()[0:2])
    context_data['username_1'] = username
    if cache.get(f"otp_{username}") != None:
        if request.method == "POST":
            get_email = request.POST.get("email_input")
            try:
                validate_email(get_email)
            except ValidationError as e:
                messages.error(request, _("Invalid email"))
                return render(request, "verify_otp_another_email.html", context_data)
            else:
                get_otp_data = cache.get(f"otp_{username}")
                user = get_otp_data['user']
                user.email = get_email
                user.save()
                otp_verifications_instance = get_otp_data["otp_verifications_instance"]
                # make the old otp verifications instance status to cancelled
                OTPVerifications.objects.filter(otp_secret_key_id=otp_verifications_instance.otp_secret_key_id).update(otp_verified_at=None, otp_status="cancelled")
                # delete the old otp data from cache
                cache.delete(f"otp_{username}")
                
                send_otp_to_email_or_phone_when_user_ask(user, 2)
                messages.success(request, _("We have sent a new OTP to your new email (%(email)s)") % {'email': get_email})
                return redirect("Users:email-verification-otp", username)
                
        else:
            return render(request, "verify_otp_another_email.html", context_data)
    else:
        return redirect("Users:login")
        
@login_required
def verify_phone_number_using_otp(request):
 
    # apply language country system on this function view
    language = BookstoreHome()
    language.called_from_function_view = True
    # check if the current site page language is the one selected from user
    url_if_exists = language.dispatch(request=request)
    if url_if_exists is not None:
        return redirect(url_if_exists)
    # get the context data fro translation
    context_data = language.get_context_data()
    # get the base template rtl or ltr
    context_data = language.extend_template_variable(context_data, get_language()[0:2])
    # get the username
    username = request.user.username
    # get the otp hole data from cache
    cache_key = f"otp_{username}_for_phone_activation"
    otp_hole_data = cache.get(cache_key)
    # check if the user still have the permission
    get_access_and_security_verified = cache.get(f"{request.user.user_id}_access_and_security_verified")
    if get_access_and_security_verified == False or get_access_and_security_verified == None:
            return redirect("Users:access-and-security-verify", username)
    # check if the user have already verified his phone number
    if cache.get(f"{request.user.user_id}")["user_object"].is_have_active_phone:
         return redirect("Users:profile", username=username)
    # check that the cache not returns None
    if otp_hole_data is not None:
        # get the otp data
        otp_data = otp_hole_data["otp_data"]
        # get the user object
        user = otp_hole_data["user"]
        
        if request.method == "POST":
            # subdivision the otp_data
            otp_secret_key = otp_data['secret_key']
            otp_valid_til = otp_data['valid_til']
            otp_interval = otp_data['interval']
            # get the otp entered by user
            otp_entered_by_user = request.POST.get("phone_number_verification_otp")
            
            # check that the otp_secret_key and otp_valid_til are not None (empty)
            if otp_secret_key and otp_valid_til is not None:
                valid_date = datetime.fromisoformat(otp_valid_til)
                # check that the otp is not expired yet
                if valid_date > datetime.now():
                    # create the otp validation session
                    totp = pyotp.TOTP(otp_secret_key, interval=otp_interval*60)
                    # Check the otp entered by user is correct
                    if totp.verify(otp_entered_by_user):
                        # update the user object in the db
                        user.is_have_active_phone = True
                        user.save()
                        # update the user in request.user
                        request.user = user
                        # update the user in cache
                        # get the cache
                        cache_user_to_update = cache.get(user.user_id)
                        cache_user_to_update["user_object"] = user
                        # update the cache
                        cache.set(user.user_id, cache_user_to_update, None)
                        cache.set(user.username, user, None)
                        # update the OTPVerifications instance
                        OTPVerifications.objects.filter(otp_secret_key_id=otp_hole_data["otp_verifications_instance"].otp_secret_key_id).update(otp_verified_at=timezone.now(), otp_status="confirmed")
                        # delete the otp_data from cache
                        cache.delete(cache_key)
                        # create the success message
                        messages.success(request, _("Your have successfully activate your phone number"))
                        # redirect the user to the Access and security page to see the modifications
                        return redirect("Users:access-and-security", user.username)
                    # Not correct
                    else:
                        messages.error(request, _("""
                                                  Invalid OTP.
                                                  Try agin
                                                  """))
                        return redirect("Users:phone-number-otp-verification")
                # OTP expired
                else:
                    # update the OTPVerifications DB model
                    otp_verifications_instance = otp_hole_data["otp_verifications_instance"]
                    # otp_verified_at=None, otp_status="expired"
                    OTPVerifications.objects.filter(otp_secret_key_id=otp_verifications_instance.otp_secret_key_id).update(otp_verified_at=None, otp_status="expired")
                    new_cache = {
                    'user': user,
                    'otp_data': otp_data,
                    "otp_verifications_instance": otp_verifications_instance,
                    "otp_expired": True,
                    }
                    cache.set(cache_key,new_cache, timeout=None)
                    messages.error(request, _("The OTP has expired"))
                    return redirect("Users:phone-number-otp-verification")
            # Are None
            else:
                # update the OTPVerifications DB model
                otp_verifications_instance = otp_hole_data["otp_verifications_instance"]
                # otp_verified_at=None, otp_status="expired"
                OTPVerifications.objects.filter(otp_secret_key_id=otp_verifications_instance.otp_secret_key_id).update(otp_verified_at=None, otp_status="error_session")
                new_cache = {
                    'user': user,
                    'otp_data': None,
                    "otp_verifications_instance": otp_verifications_instance,
                    "otp_expired": True,
                }
                cache.set(cache_key,new_cache, timeout=None)
                messages.error(request, _("Invalid session OTP"))
                return redirect("Users:phone-number-otp-verification")
        # request not post
        else:
            # check that the otp data is exists (there is an otp to use)
            if otp_data is not None:
                time = datetime.fromisoformat(otp_data['valid_til'])
                time = time - datetime.now()
                time = str(time)[2:7]
                context_data.update({'username_1':username, 'interval':f"{time}"})
                return render(request, "activate_phone_number.html", context_data)
            # else make it as expired
            else:
                context_data.update({'username_1':username, 'interval':f"00:00"})
                return render(request, "activate_phone_number.html", context_data)     
    # return None
    else:
        # get the user object
        user = get_user_model().objects.get(username=username)
        # create a OTP for phone number activation
        send_otp_to_email_or_phone_when_user_ask(user, 2, for_email_confirmation=False,for_phone_confirmation=True, cache_custom_key=cache_key)
        # make message to tell the user that we have sent a otp to his email
        messages.success(request, _("We have successfully sent an OTP via SMS your phone"))
        # get the OTP expiration date
        otp_hole_data = cache.get(cache_key)
        if otp_hole_data is not None:
            otp_expiration_data = otp_hole_data['otp_data']['valid_til']
            # calculate the remaining time
            time = datetime.fromisoformat(otp_expiration_data)
            time = time - datetime.now()
            time = str(time)[2:7]
            context_data.update({'username_1':username, 'interval':f"{time}"})
            return render(request, "activate_phone_number.html", context_data)
        else:
            messages.error(request,_("We are not able to send the otp via this phone number"))
            return redirect(request.META.get('HTTP_REFERER'))

@login_required   
def verify_phone_number_using_otp_resend(request):
    # get the username
    username = request.user.username
    # get the otp hole data from cache
    cache_key = f"otp_{username}_for_phone_activation"
    # check if the user still have the permission
    get_access_and_security_verified = cache.get(f"{request.user.user_id}_access_and_security_verified")
    if get_access_and_security_verified == False or get_access_and_security_verified == None:
            return redirect("Users:profile", username=username)
    # check if the user have already verified his phone number
    if cache.get(f"{request.user.user_id}")["user_object"].is_have_active_phone:
         return redirect("Users:profile", username=username)
    if request.method == "GET":
        otp_hole_data = cache.get(cache_key)
        if otp_hole_data is not None:
            user = otp_hole_data["user"]
            otp_verifications_instance = otp_hole_data["otp_verifications_instance"]
            otp_old_data = otp_hole_data['otp_data']
            interval = otp_old_data['interval']
            # make the old otp verifications instance status to cancelled only if the old otp was hold
            if otp_verifications_instance.otp_status == "hold":
                OTPVerifications.objects.filter(otp_secret_key_id=otp_verifications_instance.otp_secret_key_id).update(otp_verified_at=None, otp_status="cancelled")
            # delete the old otp data from cache
            cache.delete(cache_key)
            send_otp_to_email_or_phone_when_user_ask(user, interval, for_email_confirmation=False, for_phone_confirmation=True, cache_custom_key=cache_key)
            messages.success(request, _("We have sent a new OTP to your phone number."))
            return redirect("Users:phone-number-otp-verification")
        else:
            return redirect("User:login")
        
            
def privacy_policy(request):
    return render(request, "policy.html")

def activate_the_django_translation_for_htmx(request):
     # apply country language system on htmx methods
    if not request.user.is_authenticated:
        user_ip = get_user_ip_function(request)
        get_user_data = cache.get(user_ip[0])
        if get_user_data is not None:
            try:
                selected_lang = get_user_data["selected_language"]
                activate(selected_lang.language_code)
            except:
                pass
    else:
        get_user_data = cache.get(request.user.user_id)
        if get_user_data is not None:
            try:
                selected_lang = get_user_data["selected_language"]
                activate(selected_lang.language_code)
            except:
                pass

# Htmx based function
def check_username_existence(request):
    activate_the_django_translation_for_htmx(request)
    if request.method == "POST":
        username = request.POST.get("username")
        if username != "":
            if get_user_model().objects.filter(username=username).exists():
                return HttpResponse(f"<div class=\"error-message-for-checking\">{_('This username already exists')}</div>")
            else:
                return HttpResponse(f"<div class=\"success-message-for-checking\">{_('This username is available')}</div>")
        else: return HttpResponse("")
        

def check_email_existence(request):
    activate_the_django_translation_for_htmx(request)
    if request.method == "POST":
        email = request.POST.get("email")
        if email != "":
            if get_user_model().objects.filter(email=email).exists():
                return HttpResponse("<div class=\"error-message-for-checking\">" + _("This email already exists") + "</div>")
            else:
                return HttpResponse("<div class=\"success-message-for-checking\">" + _("This email is available") + "</div>")
        else: return HttpResponse("")
        
def check_phone_number_existence(request):
    activate_the_django_translation_for_htmx(request)
    if request.method == "POST":
        phone_number = request.POST.get("phone_number")
        if phone_number != "":
            if get_user_model().objects.filter(phone_number=phone_number).exists():
                return HttpResponse("<div class=\"error-message-for-checking\">" + _("This phone number already exists") + "</div>")
            else:
                return HttpResponse("<div class=\"success-message-for-checking\">" + _("This phone number is available") + "</div>")
        else: return HttpResponse("")
        
        
def add_or_update_user_profile_image(request, username):
    if request.method == "POST":
        user = cache.get(f"{username}")
        image_name = request.FILES["add_or_update_image_profile"]
        iamge_path = upload_user_profile_image(user, image_name)
        validate = user.validate_image(iamge_path)
        if user.profile_img != "":
            if validate:
                user.profile_img = image_name
                user.save()
                cache.set(f"{username}", user, timeout=None)
                return HttpResponse(f"""
                                    <img src="{user.profile_img.url}" alt="User" class="user-photo">
                                    """)
            else:
                messages.error(request, _("""
                                          "Invalid image extension.
                                          The image extension must be one of this (.jpg, .png, .jpeg).
                                          Try again"
                                          """))
                return HttpResponseClientRedirect(f"/users/profile/{user.username}")
        else:
            if validate:
                user.profile_img = image_name
                user.save()
                cache.set(f"{username}", user, timeout=None)
                messages.success(request, _("You have successfully add your profile image"))
                return HttpResponseClientRedirect(f"/users/profile/{user.username}")
            else:
                messages.error(request, _("""
                                          "Invalid image extension.
                                          The image extension must be one of this (.jpg, .png, .jpeg).
                                          Try again"
                                          """))
                return HttpResponseClientRedirect(f"/users/profile/{user.username}")
            
def delete_user_profile_image(request, username):
    if request.method == "GET":
        user = cache.get(f"{username}")
        if user.profile_img != "":
            user.profile_img = ""
            user.save()
            cache.set(f"{username}", user, timeout=None)
            messages.success(request, _("The image has been successfully deleted"))
            return HttpResponseClientRedirect(f"/users/profile/{user.username}")
        else:
            messages.error(request, _("No image found to delete"))
            return HttpResponseClientRedirect(f"/users/profile/{user.username}")
                

            
        

        



        
