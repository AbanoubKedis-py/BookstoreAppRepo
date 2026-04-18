from django.urls import path, re_path
# to add the static dire of the project to the main setting file
from django.conf import settings
from django.conf.urls.static import static
# add some views
from .views import app_setting
from .field_value_autocomplete import DefaultTextInTheWebAutocompleteWPN, AdminAreaTypeReducedOnParentSelected
from .language_country_system import update_user_country, update_user_language


app_name = "BSPS" # BSPS = BooksStoreProjectSetting

urlpatterns = [
    path("",app_setting, name="app-setting"),
    path("change_country/<str:pk>", update_user_country, name='change_country'),
    path("change_language/<str:pk>", update_user_language, name='change_language'),
    
    # for autocomplete fields
    # this will work to make the wpn filed in DefaultTextInWebpage model support searching
    re_path('wpn_autocomplete_dtw/$', DefaultTextInTheWebAutocompleteWPN.as_view(), name="wpn-autocomplete-dtw"),
    re_path('admin_area_type_reduced_on_parent_selected/$', AdminAreaTypeReducedOnParentSelected.as_view(), name="admin-area-type-reduced-on-parent-selected"),
    
]

htmx_urlpattern = []


urlpatterns += htmx_urlpattern

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[3])

