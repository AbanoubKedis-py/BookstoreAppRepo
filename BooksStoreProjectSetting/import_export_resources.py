from import_export import resources
from import_export.fields import Field
from import_export.widgets import ForeignKeyWidget
from .models import AdminArea, Country, AdminAreaType
from django.utils.translation import gettext_lazy as _, get_language_info
from tablib import Dataset
from .utils import get_translatable_field_with_language_code
import pandas as pd
import uuid


def remove_column(dataset=None, column_name=None):
    """
    This method will remove an entire column from the dataset and then return it

    Args:
        dataset (Dataset, required): Take the dataset that wanted to be modified.
        column_name (string, required): Take the name of the column wanted to be removed.

    Returns:
        Dataset: return a dataset after remove the column
    """
    # check if the parameters aren't None
    if dataset is not None and column_name is not None:
        header_list = [str(header) for header in dataset.headers]
        # check if the column exists
        try:
            column_index = header_list.index(column_name)
            new_dataset = Dataset(headers=header_list[1::])
            for row_index in range(0, dataset.height):
                row = list(dataset[row_index])
                row.pop(column_index)
                row = tuple(row)
                new_dataset.append(row)
            return new_dataset
        # column not exists
        except:
            print(f"Column '{column_name}' not found in dataset.")
            return dataset

    else:
        return None

class AdminAreaResource(resources.ModelResource):
    country = Field(attribute="country", column_name="country", widget=ForeignKeyWidget(Country, 'country_numeric_code'))
    aa_type = Field(attribute="aa_type", column_name="admin_area_type", widget=ForeignKeyWidget(AdminAreaType, 'aat_id'))
    aa_parent = Field(attribute="aa_parent", column_name="Part of", widget=ForeignKeyWidget(AdminArea, "aa_id"))
    add_helper_row = Field(attribute="add_helper_row")
    add_translations = Field(attribute="add_translations")
    add_parent_name_or_id = Field(attribute="Add parent name or id")
    is_add_helper = True
    is_add_translation = True
    is_add_parent_name_or_id = True
    is_modified = False
    
    
    
    class Meta:
        model = AdminArea
        import_id_fields = ["aa_id"]
        fields = ("add_parent_name_or_id","add_translations","add_helper_row","aa_id", "country", "aa_type", "aa_code", "aa_name", "aa_local_name", "aa_description", "aa_parent", "aa_postal_code_list")
        skip_unchanged = True
        report_skipped = True
        
    def after_export(self, queryset, dataset, **kwargs):
        # add a helper text row
        # check if the add_helper_row exists among the headers so we will add a help text fro each attribute
        # print(kwargs["export_fields"])
        # print("type(dataset): ", type(dataset))
        translatable_fields_keys = get_translatable_field_with_language_code(self.Meta.model)   
        if self.is_add_translation:
            data2 = Dataset(headers=translatable_fields_keys)
            for obj in queryset:
                data_row = []
                for key in translatable_fields_keys:
                    try:
                        data_row.append(obj.i18n[key])
                    except:
                        data_row.append("")
                data2.append(tuple(data_row))

            for header in data2.headers:
                col_data = [row[data2.headers.index(header)] for row in data2._data]
                dataset.append_col(col_data, header=header)
            self.adding_translation_finished = True
            
        if self.is_add_helper:
            if self.is_add_translation:
                help_list = [_("add aa_id or leave it as its"), _("insert here the country code"), _("insert here the admin area type code"), _("insert here the admin area code"), _("insert here the admin area name"), _("insert here the admin area local name"), _("insert here a description for the admin area")]
                for lang in translatable_fields_keys:
                    help_list.append(_("Translation Field for %(lang)s") % {"lang":get_language_info(lang[-2::])["name"]})
                dataset.insert(0, help_list)
            else:
                dataset.insert(0, [_("add aa_id or leave it as its"), _("insert here the country code"), _("insert here the admin area type code"), _("insert here the admin area code"), _("insert here the admin area name"), _("insert here the admin area local name"), _("insert here a description for the admin area")])
                        
            
            
        return super().after_export(queryset, dataset, **kwargs)
    
    def before_export(self, queryset, **kwargs):
        # check before export is the add_helper_row exists in export_fields inside the kwargs
        try:
            kwargs["export_fields"].remove("add_helper_row")
            # if exists remove it from the fields
            self.fields.pop("add_helper_row")
            # set is_add_helper to True so when it used inside hte after_export method can check if the use want to add helper row or not
            self.is_add_helper = True
            # the add_helper_row not exists
            meta_field_list = list(self.Meta.fields)
            meta_field_list.remove("add_helper_row")
            self.Meta.fields = tuple(meta_field_list)
        except:
            # will set the is_add_helper to False, so when it used inside the after_export method can check if the user want to add helper row or not, and in our the helper row will not be added
            self.is_add_helper = False
            
        try:
            self.add_translations = True
            kwargs["export_fields"].remove("add_translations")
            
        except:
            self.is_add_translation = False

        # Check before export if add_parent_name_or_id is checked or not
        # so we can add the admin area parent name of parent id
        try:
            kwargs["export_fields"].remove("add_parent_name_or_id")
            self.fields.pop("add_parent_name_or_id")
            # change the aa_parent to display ony the name
            self.fields['aa_parent'].widget.field = "aa_name"
        except:
            self.is_add_parent_name_or_id = False
        return super().before_export(queryset, **kwargs)
    
    

    
    
    def before_import(self, dataset, **kwargs):
        try:
            model_id = uuid.UUID(str(dataset[0][0]))
        except:
            del dataset[0]
        return super().before_import(dataset, **kwargs)
    
    def before_import_row(self, row, **kwargs):
        if len(row) > len(self.fields) - 2 and not self.is_modified:
            self.is_modified = True
            fields_list = list(self.Meta.fields)
            translated_fields = [field for field in list(AdminArea.objects.first().i18n.keys())]
            fields_list+= translated_fields
            update_dict = {}
            for field in translated_fields:
               update_dict[field] = Field(attribute=field, column_name=field)
            self.fields.update(update_dict)
            self.Meta.fields = tuple(fields_list)
           
        return super().before_import_row(row, **kwargs)
    
    
        
    
        
    