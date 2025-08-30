from django.contrib import admin
from .models import AdminAreaType, AdminArea
from django.utils.translation import gettext_lazy as _



class AdminAreaTypeCustomFilter(admin.SimpleListFilter):
    title = _("Admin Area Type")
    parameter_name = "admin_area_type"

    # Define the available options for the filter
    def lookups(self, request, model_admin):
        return [(area_type.aat_id, area_type.__str__) for area_type in AdminAreaType.objects.filter(aat_level=1)]

    # Filter the queryset based on the selected admin area type
    def queryset(self, request, queryset):
        if self.value():
            return queryset.filter(aa_type=self.value())
        return queryset
    

