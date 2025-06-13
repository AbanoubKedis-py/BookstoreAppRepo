from dal import autocomplete
from BooksStoreProjectSetting.models import Country, Governorate, Cites

class CountryAutocomplete(autocomplete.Select2QuerySetView):
    def get_queryset(self):
        if not self.request.user.is_authenticated:
            return Country.objects.none()
        
        get_all_countries = Country.objects.all()
        
        if self.q:
            get_all_countries = get_all_countries.filter(country_name__istartswith = self.q)
            
        
        return get_all_countries.order_by('country_name')
    
    
    
    
class GovernorateDependentCountry(autocomplete.Select2QuerySetView):
    def get_queryset(self):
        if not self.request.user.is_authenticated:
            return Governorate.objects.none()
        
        get_all_governorate = Governorate.objects.all()
        
        country = self.forwarded.get('country', None)
        
        if country:
            get_all_governorate = get_all_governorate.filter(country__country_numeric_code = country)
        
        if self.q:
            get_all_governorate = get_all_governorate.filter(governorate_name__istartswith = self.q)
            
        
        return get_all_governorate.order_by('governorate_name')
    
    
class CityDependentGovernorate(autocomplete.Select2QuerySetView):
    def get_queryset(self):
        if not self.request.user.is_authenticated:
            return Cites.objects.none()
        
        else:
            get_all_cities = Cites.objects.all()
            
            governorate = self.forwarded.get('governorate', None)
            
            if governorate:
                get_all_cities = get_all_cities.filter(governorate__governorate_id = governorate)
            
            if self.q:
                get_all_cities = get_all_cities.filter(city_name__istartswith = self.q)
            
            
            return get_all_cities.order_by('city_name')
        