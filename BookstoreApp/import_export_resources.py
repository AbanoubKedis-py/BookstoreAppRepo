from import_export import resources
from import_export.fields import Field
from import_export.widgets import ForeignKeyWidget, ManyToManyWidget
from .models import BookCategory, State, Book, BookInventory, BookSeries, Author, BookMedia, BookImages, BookCopyType
from django.utils.translation import gettext_lazy as _
import math

class BookCategoryResource(resources.ModelResource):
    category_state = Field(attribute="category_state", column_name="category_state", widget=ForeignKeyWidget(State, 'state_name'))
    class Meta:
        model = BookCategory
        # 
        import_id_fields = ["category_id"]
        # the field wanted to be exported and imported
        fields = ("category_id", "category_name", "category_description", "category_state", "category_data")
        # it there is more than one row in the sheet that have the same id, it will consider it as an update 
        skip_unchanged = True
        # it will display what rows are updated ans what rows are created
        report_skipped = True
        
        
class BookResource(resources.ModelResource):
    # foreign key fields
    book_inventory = Field(attribute="book_inventory", column_name="book_inventory/book_stock", widget=ForeignKeyWidget(BookInventory, "bi_sku"))
    book_series = Field(attribute="book_series", column_name="book_series", widget=ForeignKeyWidget(BookSeries, "series_name"))
    # M2M (many-to-many relationship) fields
    book_author = Field(attribute="book_author", column_name="book_author", widget=ManyToManyWidget(Author, field="author_nickname", separator=","))
    book_category = Field(attribute="book_category", column_name="book_category", widget=ManyToManyWidget(BookCategory, field="category_name", separator=","))
    book_copy_type = Field(attribute="book_copy_type", column_name="book_copy_type", widget=ManyToManyWidget(BookCopyType, field="bct_name", separator=","))
    class Meta:
        model = Book
        import_id_fields = ["book_id"]
        fields = ("book_id", "book_title", "book_publication_date", "book_publication_number", "book_description", "book_small_part", "book_quantity", "book_price", "book_inventory", "book_series", "book_author", "book_category", "book_copy_type")
        skip_unchanged = True
        report_skipped = True
        
        
    
    def after_export(self, queryset, dataset, **kwargs):
        # print("dataset[0]: ", dataset[0])
        # add a helper text row
        dataset.insert(0, [_("add book_id or leave it blank"), _("Add the book title"), _("Add the book publication date"), _("Add the book publication number"), _("Add a description for the book"), _("insert here the path in which the book sample pdf exists"), _("insert here the book quantity"), _("insert here the book price"), _("insert here the book inventory sku code"), _("insert here the book series name"), _("insert here the book author nickname, note that you can add more than one other by separating them using comma (,)"), _("insert here the book category name, note that you can add more than one other by separating them using comma (,)"), _("insert here the book copy  type, note that you can add more than one other by separating them using comma (,)")])
        
        dataset = self.add_to_book_dataset_book_media_and_book_images(queryset, dataset)
        

        # dataset.append_col(book_image_book_id_list, header="Book ID form image")
        # dataset.append_col(book_image_book_image_name_list, header="Book image name")
        # dataset.append_col(book_image_book_image_path_list, header="Book image path")
        return super().after_export(queryset, dataset, **kwargs)
    
    def before_import(self, dataset, **kwargs):
        # remove the helper text row at index 0
        del dataset[0]
        return super().before_import(dataset, **kwargs)
    
    def add_to_book_dataset_book_media_and_book_images(self, queryset,dataset):
        """
        This method is used to add the media and images for the book to the dataset

        the dataset set is and instance of class called "Dataset"
        The "Dataset" class is imported from tablib library and there is a link of it's documentation
        Documentation link: https://tablib.readthedocs.io/en/stable/
        
        Notice if you want to add a row to the dataset for specific column and in your table extra columns, you should add an empty string ("") to those columns, in order to make the hole table have the same number of rows
        If you want to add a column to the dataset, and the column records in the column exceed the number of rows already in the table, you should add an empty string to those records, in order to make the hole table have the same number of row
        In summary, you the hole table fo the dataset should have the same row and column size, otherwise it will gives errors
        Args:
            queryset: take the queryset
            dataset: take the dataset wanted to be modified

        Returns:
            dataset
        """
        # here storing as dic the book media type names
        bm_type = {'VN':_("Video"), "VL":_("Video as link"), 'FI':("File"), "AL":_("ALL")}
        # here will take all the ids of the book media
        book_media_book_id_list = []
        # here will take all the media type names for the book media
        book_media_type_list = []
        # here will take all the media path of videos for the book media
        book_media_video_list = []
        # here will take all the videos as link for the book media
        book_media_video_as_link_list = []
        # here will take all the path of any file type for the book media
        book_media_file_list = []
        
        # here will take all the ids of the book images
        book_image_book_id_list = []
        # here will take all the image names for the book images
        book_image_book_image_name_list = []
        # here will take all the paths of images for the book images
        book_image_book_image_path_list = []
        
        # iterate over each book in queryset and get book media and book images from the related models and add them to the lists. Then add these lists to the dataset as columns.
        for q in queryset:
            # get the book media and book images for the current book from the related models and add them to the lists.
            get_book_media = BookMedia.objects.filter(bm_book=q).select_related()
            get_book_images = BookImages.objects.filter(bi_book=q).select_related()
            # check if the current book have book media
            if get_book_media.exists():
                # iterate over each book media and add the id, media type, media path to the lists
                for media in get_book_media:
                    book_media_book_id_list.append(str(media.bm_book.book_id))
                    book_media_type_list.append(str(bm_type[media.bm_type]))
                    book_media_video_list.append(str(media.bm_video))
                    book_media_video_as_link_list.append(str(media.bm_video_link))
                    book_media_file_list.append(str(media.bm_file))
            # check if the current books have images
            if get_book_images.exists():
                # iterate over each book image and add the id, image name, image path to the lists
                for image in get_book_images:
                    book_image_book_id_list.append(str(image.bi_book.book_id))
                    book_image_book_image_name_list.append(str(image.bi_image_name))
                    book_image_book_image_path_list.append(str(image.bi_image))
        # store the length of rows in dataset, book_images_id_list and book_media_id_list to figure out which of them has the biggest length     
        list_of_datasets_row_length = [len(dataset), len(book_image_book_id_list), len(book_media_book_id_list)]
        # get the max length
        get_the_max_length = max(list_of_datasets_row_length)
        # add empty rows to the dataset to make all the rows have the same length
        for x in range(list_of_datasets_row_length[0], get_the_max_length):
            dataset.append([""*i for i in range(1, len(dataset.headers) + 1)])
        for x in range(list_of_datasets_row_length[2], get_the_max_length):   
            book_media_book_id_list.append("")
            book_media_type_list.append("")
            book_media_video_list.append("")
            book_media_video_as_link_list.append("")
            book_media_file_list.append("")
        for x in range(list_of_datasets_row_length[1], get_the_max_length):
            book_image_book_id_list.append("")
            book_image_book_image_name_list.append("")
            book_image_book_image_path_list.append("")
        # add the modified data to the dateset
        dataset.append_col(book_media_book_id_list, header=_("Book ID for media"))
        dataset.append_col(book_media_type_list, header=_("Book media type"))
        dataset.append_col(book_media_video_list, header=_("Book video"))
        dataset.append_col(book_media_video_as_link_list, header=_("Book video link"))
        dataset.append_col(book_media_file_list, header=_("Book media file"))
        
        dataset.append_col(book_image_book_id_list, header=_("Book ID form image"))
        dataset.append_col(book_image_book_image_name_list, header=_("Book image name"))
        dataset.append_col(book_image_book_image_path_list, header=_("Book image path"))
        # return the dataset
        return dataset
        
        