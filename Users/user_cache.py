from django.core.cache import cache
from .models import ExtendedUser, create_user_data_dictionary_cache

# This python file will be responsible for handling the user and its data in cache and db

# holding time for the anonymous user


def help_function():
    """
    This help function will explain all the information about the user cache
    _______________________________________________________________________
    The main goal of that system is to reduce the number of queries to the data base
    
    We have 2 types of user:
    First the user already registered in the database (already signed up)
    Second the user not registered in the data base, so it's name anonymous user (user not yet signed up)
    
    The data of the first user will be stored in the cache form the moment in which that user is logged in, so it's mean when he will log out, the data from the cache will be cleared
    
    The data of the second user will be stored temporarily (one hour) in the cache, so it's gives time to that user to navigate in the site and then singed up
    
    The data of both users will be stored in a dictionary form
    Those data will be an db object
    For the first type of user, each relation in the db will be added to the dictionary as a single db object, so it will not make queries for relational objects
    
    The data could be nested dictionaries
    
    The data that will be stored in the cache for the first type of user are
    1) An object db from ExtendUser model
    2) An object form the Country model, for the selected country
    3) A list of objects of languages supported for country selected from SupportedLanguages model
    4) An object from the SupportedLanguages for the selected language
    
    The data fro the second type of user will be
    1) An object form the Country model, for the selected country
    2) A list of objects of languages supported for country selected from SupportedLanguages model
    3) An object from the SupportedLanguages, for the selected language

    Args:
        anonymous_user (bool, optional): _description_. Defaults to True.
    """
    
class RegisterUser():
    user_id = None
    def __init__(self, user_id):
        """
        This constructor will initialize the data in cache for the registered user
        """
        self.user_id = user_id
        # create the user data dictionary
        if cache.get(f"{user_id}") is None:
            user_data_dict = create_user_data_dictionary_cache(True, user_id)
            cache.set(f"{user_id}", user_data_dict, None)
    
    def get_user_registered_data(self):
        """
        This function will return the user registered data from the cache, so it help to reduce the number of queries to the database

        Args:
            user_id (str): take the id of the user (primary key)

        Returns:
            
            (dict): if the user data exists in the cache, return it (as dictionary) otherwise return None
        """
        # get the user data from cache
        get_user_data = cache.get(f"{self.user_id }")
        # check if that user exists in the cache 
        if get_user_data is not None:
            # return the exists user data
            return get_user_data
        else:
            # return non existent user data
            return None
    
    
    def add_update_user_registered_data(self, data_dictionary):
        """
        This function will add or update the user registered data to the cache, so it help to reduce the reduce the number of queries to the database

        Args:
            user_id (str): take the id of the user
            data_dictionary (dict): take the user data in a form of dictionary
        """
        # set the user data in the cache
        cache.set(f"{self.user_id}", data_dictionary,None)
        
    def get_specific_registered_user_data(self, specific_data):
        """
        Return a specific data from the cache for the registered user
        If this data is not available, it will return None, this functionality will work using try and exception

        Args:
            user_ip (str): take the user ip as a key for the dictionary
            specific_data (str): take the specific data key to be retrieved from the cache
        Returns:
            if the data is available, return it otherwise will return None
        """
        try:
            get_data = cache.get(f"{self.user_id}")[f"{specific_data}"]
            return get_data
        except:
            return None
        
    def add_specific_data_to_cache(self, specific_data_key, specific_data_value):
        """
        This method will add for the registered user in the cache a specific value 

        Args:
            user_ip (str): take the user ip as a key for the dictionary
            specific_data_key (str): the specific data key
            specific_data_value (_type_): specific data value
        """
        # get the anonymous user data dictionary
        registered_user_data = self.get_user_registered_data()
        # update the specific data
        registered_user_data[f"{specific_data_key}"] = specific_data_value
        
        self.add_update_user_registered_data(registered_user_data)
        

class NotRegisteredUser():
    data_in_cache_time_out = 60*60
    user_ip = None
    def __init__(self, user_ip):
        """
        The constructor will initialize the data of the anonymous user in the cache

        Args:
            user_ip (str): take the user ip ad a key for the dictionary
        """
        self.user_ip = user_ip
        # set the user data in the cache is cache is empty
        if cache.get(f"{user_ip}") is None:
            # create the user data dictionary
            anonymous_user_data_dictionary = create_user_data_dictionary_cache(False, user_ip)
            cache.set(f"{user_ip}", anonymous_user_data_dictionary, self.data_in_cache_time_out)
        
    def get_anonymous_user_data(self):
        """
        This function will get the data for the anonymous user

        Args:
            user_ip (str): take the user ip ad a key for the dictionary

        Returns:
            dict: if the anonymous user data exists in the cache, return it (as dictionary) otherwise return None
        """
        # get the user data from cache
        get_anonymous_user_data = cache.get(f"{self.user_ip}")
        # check if that user exists in the cache
        if get_anonymous_user_data is not None:
            # return the exists anonymous user data
            return get_anonymous_user_data
        else:
            None
            
    def  add_update_anonymous_user_data(self, data_dictionary):
        """
        This function will update or add the anonymous user data to the cache

        Args:
            use_ip (str): take the user ip ad a key for the dictionary
            data_dictionary (dict): take the user data in a dictionary form
        """
        cache.set(f"{self.user_ip}", data_dictionary, self.data_in_cache_time_out)
        
    def get_specific_anonymous_user_data(self, specific_data):
        """
        Return a specific data from the cache for the anonymous user
        If this data is not available, it will return None, this functionality will work using try and exception

        Args:
            user_ip (str): take the user ip as a key for the dictionary
            specific_data (str): take the specific data key to be retrieved from the cache
        Returns:
            if the data is available, return it otherwise will return None
        """
        try:
            get_data = cache.get(f"{self.user_ip}")[f"{specific_data}"]
            return get_data
        except:
            return None
        
    def add_specific_data_to_cache(self, specific_data_key, specific_data_value):
        """
        This method will add for the anonymous user in the cache a specific value 

        Args:
            user_ip (str): take the user ip as a key for the dictionary
            specific_data_key (str): the specific data key
            specific_data_value (_type_): specific data value
        """
        # get the anonymous user data dictionary
        anonymous_user_data = self.get_anonymous_user_data()
        # update the specific data
        anonymous_user_data[f"{specific_data_key}"] = specific_data_value
        
        self.add_update_anonymous_user_data(anonymous_user_data)
    
    

        
        