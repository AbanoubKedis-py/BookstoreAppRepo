from import_export import resources
from import_export.fields import Field
from import_export.widgets import ForeignKeyWidget
from .models import AdminArea, Country, AdminAreaType
from django.utils.translation import gettext_lazy as _
from tablib import Dataset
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
    add_helper_row = Field(attribute="add_helper_row")
    add_translations = Field(attribute="add_translations")
    is_add_helper = True
    is_add_translation = True
    is_modified = False
    
    
    
    class Meta:
        model = AdminArea
        import_id_fields = ["aa_id"]
        fields = ("add_translations","add_helper_row","aa_id", "country", "aa_type", "aa_code", "aa_name", "aa_local_name", "aa_description")
        skip_unchanged = True
        report_skipped = True
        
    def after_export(self, queryset, dataset, **kwargs):
        # add a helper text row
        # check if the add_helper_row exists among the headers so we will add a help text fro each attribute
        # print(kwargs["export_fields"])
        if self.is_add_helper:
            if self.is_add_translation:
                dataset.insert(0, [_("add aa_id or leave it as its"), _("insert here the country code"), _("insert here the admin area type code"), _("insert here the admin area code"), _("insert here the admin area name"), _("insert here the admin area local name"), _("insert here a description for the admin area")])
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
            kwargs["export_fields"].remove("add_translations")
            self.fields.pop("add_translations")
            fields_list = list(self.Meta.fields)
            fields_list.remove("add_translations")
            translated_fields = [field for field in list(queryset[0].i18n.keys())]
            fields_list+= translated_fields
            update_dict = {}
            for field in translated_fields:
               update_dict[field] = Field(attribute=field, column_name=field)
            self.fields.update(update_dict)
            self.Meta.fields = tuple(fields_list)
        except:
            pass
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
    
    
    
    
    # def before_import(self, dataset, **kwargs):
    #     # remove the helper text row at index 0
    #     del dataset[0]
    #     return super().before_import(dataset, **kwargs)
    
    # def add_to_book_dataset_book_media_and_book_images(self, queryset,dataset):
    #     """
    #     This method is used to add the media and images for the book to the dataset

    #     the dataset set is and instance of class called "Dataset"
    #     The "Dataset" class is imported from tablib library and there is a link of it's documentation
    #     Documentation link: https://tablib.readthedocs.io/en/stable/
        
    #     Notice if you want to add a row to the dataset for specific column and in your table extra columns, you should add an empty string ("") to those columns, in order to make the hole table have the same number of rows
    #     If you want to add a column to the dataset, and the column records in the column exceed the number of rows already in the table, you should add an empty string to those records, in order to make the hole table have the same number of row
    #     In summary, you the hole table fo the dataset should have the same row and column size, otherwise it will gives errors
    #     Args:
    #         queryset: take the queryset
    #         dataset: take the dataset wanted to be modified

    #     Returns:
    #         dataset
    #     """
    #     # here storing as dic the book media type names
    #     bm_type = {'VN':_("Video"), "VL":_("Video as link"), 'FI':("File"), "AL":_("ALL")}
    #     # here will take all the ids of the book media
    #     book_media_book_id_list = []
    #     # here will take all the media type names for the book media
    #     book_media_type_list = []
    #     # here will take all the media path of videos for the book media
    #     book_media_video_list = []
    #     # here will take all the videos as link for the book media
    #     book_media_video_as_link_list = []
    #     # here will take all the path of any file type for the book media
    #     book_media_file_list = []
        
    #     # here will take all the ids of the book images
    #     book_image_book_id_list = []
    #     # here will take all the image names for the book images
    #     book_image_book_image_name_list = []
    #     # here will take all the paths of images for the book images
    #     book_image_book_image_path_list = []
        
    #     # iterate over each book in queryset and get book media and book images from the related models and add them to the lists. Then add these lists to the dataset as columns.
    #     for q in queryset:
    #         # get the book media and book images for the current book from the related models and add them to the lists.
    #         get_book_media = BookMedia.objects.filter(bm_book=q).select_related()
    #         get_book_images = BookImages.objects.filter(bi_book=q).select_related()
    #         # check if the current book have book media
    #         if get_book_media.exists():
    #             # iterate over each book media and add the id, media type, media path to the lists
    #             for media in get_book_media:
    #                 book_media_book_id_list.append(str(media.bm_book.book_id))
    #                 book_media_type_list.append(str(bm_type[media.bm_type]))
    #                 book_media_video_list.append(str(media.bm_video))
    #                 book_media_video_as_link_list.append(str(media.bm_video_link))
    #                 book_media_file_list.append(str(media.bm_file))
    #         # check if the current books have images
    #         if get_book_images.exists():
    #             # iterate over each book image and add the id, image name, image path to the lists
    #             for image in get_book_images:
    #                 book_image_book_id_list.append(str(image.bi_book.book_id))
    #                 book_image_book_image_name_list.append(str(image.bi_image_name))
    #                 book_image_book_image_path_list.append(str(image.bi_image))
    #     # store the length of rows in dataset, book_images_id_list and book_media_id_list to figure out which of them has the biggest length     
    #     list_of_datasets_row_length = [len(dataset), len(book_image_book_id_list), len(book_media_book_id_list)]
    #     # get the max length
    #     get_the_max_length = max(list_of_datasets_row_length)
    #     # add empty rows to the dataset to make all the rows have the same length
    #     for x in range(list_of_datasets_row_length[0], get_the_max_length):
    #         dataset.append([""*i for i in range(1, len(dataset.headers) + 1)])
    #     for x in range(list_of_datasets_row_length[2], get_the_max_length):   
    #         book_media_book_id_list.append("")
    #         book_media_type_list.append("")
    #         book_media_video_list.append("")
    #         book_media_video_as_link_list.append("")
    #         book_media_file_list.append("")
    #     for x in range(list_of_datasets_row_length[1], get_the_max_length):
    #         book_image_book_id_list.append("")
    #         book_image_book_image_name_list.append("")
    #         book_image_book_image_path_list.append("")
    #     # add the modified data to the dateset
    #     dataset.append_col(book_media_book_id_list, header=_("Book ID for media"))
    #     dataset.append_col(book_media_type_list, header=_("Book media type"))
    #     dataset.append_col(book_media_video_list, header=_("Book video"))
    #     dataset.append_col(book_media_video_as_link_list, header=_("Book video link"))
    #     dataset.append_col(book_media_file_list, header=_("Book media file"))
        
    #     dataset.append_col(book_image_book_id_list, header=_("Book ID form image"))
    #     dataset.append_col(book_image_book_image_name_list, header=_("Book image name"))
    #     dataset.append_col(book_image_book_image_path_list, header=_("Book image path"))
    #     # return the dataset
    #     return dataset
        
    
        
    