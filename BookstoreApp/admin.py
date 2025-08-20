from django.contrib import admin
from django.template.loader import get_template
from django.utils.translation import gettext_lazy as _
from .models import State, BookCategory, Author, Publisher, BookSeries, BookCopyType, Book, BookImages, BookMedia, BookInventory
from .views import AddBooksFromExcelAdmin
from .forms import BookImagesInput, BookMediaInputs, BookSampleFile
from .import_export_resources import BookCategoryResource, BookResource
# from .forms import CustomConfirmImportForm, CustomImportForm
from django.shortcuts import render
# help to import/export data from/to files
from import_export.admin import ImportExportModelAdmin, ExportActionMixin, ExportActionModelAdmin


# Register your models here.

# main Admin site
class AppAdminSite(admin.AdminSite):
    site_header = _("Bookstore Admin")
    site_title = _("Bookstore Admin Portal")
    index_title = _("Welcome to the Bookstore Admin Portal")
    
    

class BookImagesInline(admin.StackedInline):
    model = BookImages
    extra = 1
    form = BookImagesInput
    fk_name = "bi_book"
    fields = ["bi_image_name","image_tag","bi_image"]
    readonly_fields = ("image_tag",)
    max_num = 10
    
    class Media:
        css = {
            "all": ["css/admin_css/image_tag.css", "css/admin_css/file_input_tag.css",],
        }
        js = ("js/admin_js/image-zoom-effect.js","js/admin_js/file_input_tag.js",)
        
        
        
        
    
class BookMediaInline(admin.StackedInline):
    model = BookMedia
    extra = 1
    form = BookMediaInputs
    fk_name = "bm_book"
    fields = ["bm_type","display_book_file_input","bm_file", "bm_video_link","display_book_video_input", "bm_video"]
    readonly_fields = ("display_book_file_input","display_book_video_input",)
    max_num = 6
    
    class Media:
        css = {
            "all": ["css/admin_css/file_input_tag.css", "css/admin_css/book_media.css"],
        }
        js = ("js/admin_js/file_input_tag.js",)
    
    


    
class BookAdmin(ImportExportModelAdmin, ExportActionModelAdmin):
    # change_list_template = "admin_templates/books_list.html"
    inlines = [BookImagesInline, BookMediaInline,]
    fieldsets = (
        (_("Book fields"), {
            'description': _("Those are the main fields for the Book table"),
            'fields': ["book_title", "book_publication_date", "book_publication_number", "book_description", "display_small_part_input","book_small_part", "book_quantity", "book_price"],
            'classes': ["wide","object_fields_module"],
        }),
        
        (_("Book Relations Fields"), {
           'description': _("Those are the fields that make relations between other important tables link the Book Category, Book Copy type, etc..."),
           'fields': ["book_author","book_copy_type","book_category","book_inventory","book_series"],
           'classes': ["wide", "object_relations_fields_module"], 
        }),
        
        # (_("Book Images"), {
        #    'description': _("""
        #                     This part is the part in which the book images is stored.<br>
        #                     The maximum number of images could be stored is 10
        #                     """),
        #    'fields': ["book_images"],
        #    'classes': ["wide", "object_inline_images_module"], 
        # }),
        
        # (_("Book Media"), {
        #    'description': _("""
        #                     This part is the part in which the book media files is stored.<br>
        #                     The maximum number of media files could be stored is 6
        #                     """),
        #    'fields': ["book_media"],
        #    'classes': ["wide", "object_inline_media_module"], 
        # }),
    )
    # readonly_fields = ("book_images","book_media",)
    
        
    resource_class = BookResource
    form = BookSampleFile
    readonly_fields = ("display_small_part_input",)
    show_change_form_export = False
    class Media:
        css = {
            "all": ["css/admin_css/book_custom.css", "css/admin_css/file_input_tag.css"],
        }
        
        js = ("js/admin_js/file_input_tag.js",)
    
    # def add_view(self, request, form_url="", extra_context=None):
    #     # remove image_tag when in add view
    #     try:
    #         self.inlines[0].readonly_fields = ()
    #         self.inlines[0].fields.remove("image_tag")
    #     except:
    #         pass
    #     return super().add_view(request, form_url, extra_context)
    # def change_view(self, request, object_id, form_url="", extra_context=None):
    #     # add the image tag when inside the change view
    #     try:
    #         self.inlines[0].fields.index("image_tag")
    #     except:
    #         self.inlines[0].fields.append("image_tag")
    #         read_only = list(self.inlines[0].readonly_fields)
    #         read_only.append("image_tag")
    #         self.inlines[0].readonly_fields = tuple(read_only)
    #     return super().change_view(request, object_id, form_url, extra_context)
    
    # def book_images(self, *args, **kwargs):
    #     context = getattr(self.response, 'context_data', None) or {}
    #     inline = context['inline_admin_formset'] = context['inline_admin_formsets'].pop(0)
    #     return get_template(inline.opts.template).render(context, self.request)
    
    # def book_media(self, *args, **kwargs):
    #     context = getattr(self.response, 'context_data', None) or {}
    #     inline = context['inline_admin_formset'] = context['inline_admin_formsets'].pop(0)
    #     return get_template(inline.opts.template).render(context, self.request)

    # def render_change_form(self, request, *args, **kwargs):
    #     self.request = request
    #     self.response = super().render_change_form(request, *args, **kwargs)
    #     return self.response
        
        
class BookCategoryAdmin(ImportExportModelAdmin, ExportActionMixin):
    # ExportActionMixin, add to the django admin action the export action for selected db object
    resource_class = BookCategoryResource
    
    pass
    
class PersonAdmin(admin.ModelAdmin):
    add_form_template = "admin_templates/add_books_sheet.html"
    
admin.site.register(Book, BookAdmin)
admin.site.register(BookCategory, BookCategoryAdmin)
admin.site.register([State, Author, Publisher, BookSeries, BookCopyType, BookInventory])




