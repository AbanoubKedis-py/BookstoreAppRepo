from dal import autocomplete
from .models import WebsitePagesName, Country, AdminAreaType


class DefaultTextInTheWebAutocompleteWPN(autocomplete.Select2QuerySetView):
    
    def get_queryset(self):
        if not self.request.user.is_authenticated:
            return WebsitePagesName.objects.none()
        
        get_all_wpn = WebsitePagesName.objects.all()
        
        if self.q:
            get_all_wpn = get_all_wpn.filter(wpn_name__istartswith=self.q)
            
        return get_all_wpn.order_by('wpn_name')
    
class AdminAreaTypeReducedOnParentSelected(autocomplete.Select2QuerySetView):
    def get_queryset(self):
        if not self.request.user.is_authenticated:
            return AdminAreaType.objects.none()
        else:
            if not self.request.user.is_staff:
                return AdminAreaType.objects.none()
            
            get_all_admin_area = AdminAreaType.objects.all()
            get_parent_admin_area = self.forwarded.get("aa_parent", None)

            if get_parent_admin_area != "":
                return get_all_admin_area.filter(aat_level__gt = 1).filter(aat_name__icontains=self.q)
            else:
                return get_all_admin_area.filter(aat_name__icontains=self.q)



# class LanguageTextWeb(autocomplete.Select2ListView):
#     def get_list(self):
#         if not self.request.user.is_authenticated:
#             return TextInTheWeb.objects.none()
        
#         print("here in LanguageTextWeb 1")
#         language_selected = self.forwarded.get('language', None)
#         text_id = self.forwarded.get("ttw_id", None)
        
#         if text_id:
#             print("here in LanguageTextWeb 1")
#             get_text_languages_dictionary = TextInTheWeb.objects.get(ttw_id=text_id).ttw_text
#             return get_text_languages_dictionary[language_selected]
        
        
        
        
        
class ListWithForwardsView(autocomplete.Select2ListView):
    def get_list(self):
        self.forwarded.get("language")
        self.forwarded.get("checkbox")
        self.forwarded.get("select")
        self.forwarded.get("select_radio")
        self.forwarded.get("multiselect")
        self.forwarded.get("multiselect_checks")
        self.forwarded.get("multiselect_checks_poor")
        self.forwarded.get("const42")
        self.forwarded.get("reverse_name")

        return [str(self.forwarded)]
        
        