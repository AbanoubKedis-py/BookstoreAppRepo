from dal import autocomplete
from BooksStoreProjectSetting.models import Country, Governorate, Cites, AdminArea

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
        
class AdminAreaCountry(autocomplete.Select2QuerySetView):
    def get_queryset(self):
        if not self.request.user.is_authenticated:
            return AdminArea.objects.none()
        
        country_code = self.forwarded.get('country_code', None)
        parent_admin_area = self.forwarded.get('aa_parent', None)
        get_all_admin_area = AdminArea.objects.all()

        if country_code != "":
            admin_area_filtered_on_country = get_all_admin_area.filter(country=country_code, aa_type__aat_level=1).filter(aa_name__icontains=self.q)
            return admin_area_filtered_on_country
        else:
            return AdminArea.objects.none()
        

class AdminAreaLocality(autocomplete.Select2QuerySetView):
    def get_queryset(self):
        if not self.request.user.is_authenticated:
            return AdminArea.objects.none()
        
        parent_admin_area = self.forwarded.get('admin_area', None)
        get_all_admin_area = AdminArea.objects.all()

        if parent_admin_area != "":
            sub_admin_area_filtered_on_admin_area = get_all_admin_area.select_related("aa_parent").filter(aa_parent=parent_admin_area).filter(aa_name__icontains=self.q)
            
            return sub_admin_area_filtered_on_admin_area
        else:
            return AdminArea.objects.none()