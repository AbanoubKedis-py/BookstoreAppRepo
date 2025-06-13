import uuid, os
from django.db import models
from BooksStoreProjectSetting.models import Country
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from django.utils.html import format_html
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
#  to open the image
from PIL import Image



# function to help the db models
# validation functions
# validate the size of an uploaded image
def book_image_width_height_validation(image):
    """
    This function checks the width and height of an uploaded image
    the width must be equal to 300px and the height must be equal to 449px
    Args:
        image (path): will take the image path

    Raises:
        ValidationError: rase a validation error if the image width != 300px and height != 449px
    """
    # open the image using PIL lib
    img = Image.open(image)
    # get the width and height of the image
    width, height = img.size
    # check if the image width != 300px and height != 449px to rase a validation error
    if width != 300 or height != 449:
        raise ValidationError(_("""
                                Image not valid.\n
                                The image width must be 300px, not %(img_width)spx; and height must be 449px not %(img_height)spx
                                """) % {'img_width': width, 'img_height': height})
    
# Validate the img extension is .jpg, .png and .jpeg
# Validate pdf
def validate_uploaded_file_extensions(value, extensions=[]):
    ext = os.path.splitext(value.name)[1]  # [0] returns path+filename
    if extensions == []:
        extensions.append(".pdf")
    if not ext.lower() in extensions:
            raise ValidationError(_('Unsupported file extension.'))
# validate videos    
def validate_uploaded_file_video(value):
    validate_uploaded_file_extensions(value, extensions=[".mp4", ".wmv", ".flv"])
# Upload to functions
def upload_to_book_file(book , filename):
    """_summary_

    Args:
        user: take the username (Primary key)
        filename: take the photo

    Returns:
        a new path to store the image of the user profile
    """
    # return u'users_media/%s/images/%s/%s' % (str(user.username), str(timezone.now().strftime("/%Y/%m/%d")).replace('.' , '/'), filename)
    return f"books_media/{book.book_id}-{book.book_title}/trailer/{filename}"

def  upload_to_book_images(book_images, filename):
    return f"books_media/{book_images.bi_book.book_id}-{book_images.bi_book.book_title}/images/{filename}"

def  upload_to_book_media(book_media, filename):
    if book_media.bm_type == "VN":  
        return f"books_media/{book_media.bm_book.book_id}-{book_media.bm_book.book_title}/Videos/{filename}"
    else:
        return f"books_media/{book_media.bm_book.book_id}-{book_media.bm_book.book_title}/Files/{filename}"



# Create your models here.
class State(models.Model):
    state_id = models.UUIDField(primary_key=True, null=False, editable=False, default=uuid.uuid4)
    state_name = models.CharField(max_length=255, null=False, blank=False, verbose_name="State name", help_text="Enter the state name", unique=True)
    state_code = models.CharField(max_length=5, null=False, unique=True, blank=False, verbose_name="State code", help_text="Enter the code of this stat, note that it must be unique")
    state_description = models.TextField(max_length=10000, null=False, blank=False, verbose_name="State description",default="This state is...", help_text="Describe this state")
    state_data = models.JSONField(null=True, blank=True, editable=False)
    
    def __str__(self):
        return f"State: {self.state_name}"

class BookCategory(models.Model):
    category_id = models.UUIDField(primary_key=True, null=False, editable=False, default=uuid.uuid4)
    category_name = models.CharField(max_length=255, null=False, blank=False, verbose_name="Category name", help_text="Enter the category name")
    category_description = models.TextField(max_length=10000, null=False, blank=False, default="This book category ...", help_text="Describe this book category")
    category_state = models.ForeignKey(State, null=False, blank=False, on_delete=models.PROTECT, verbose_name="Category state", help_text="Select the state of this category")
    category_data = models.JSONField(null=True, blank=True, editable=False)
    
    def __str__(self):
        return f"Category: {self.category_name}"
    
    
class Author(models.Model):
    author_id = models.UUIDField(primary_key=True, null=False, editable=False, default=uuid.uuid4)
    author_first_name = models.CharField(max_length=255, null=False, blank=False, verbose_name="First name", help_text="Enter the author first name")
    author_middle_name = models.CharField(max_length=255, null=False, blank=False, verbose_name="Middle name", help_text="Enter the author middle name")
    author_last_name = models.CharField(max_length=255, null=False, blank=False, verbose_name="Last name", help_text="Enter the author last name")
    author_nickname = models.CharField(max_length=255, null=False, blank=False, verbose_name="Nickname", help_text="Enter the author nickname")
    num_of_literatures = models.PositiveIntegerField(default=1, blank=False, null=False, verbose_name="Number of Literatures", help_text="Enter the number of literature work of the author")
    num_of_awards = models.PositiveIntegerField(default=0, null=False, blank=False, verbose_name="Number of awards", help_text="Enter the number of awards that the author was awarded")
    about_author = models.TextField(max_length=10000, null=False, blank=False, default="The story of our author begin...", verbose_name="About Author", help_text="Write a brief story about the author")
    author_data = models.JSONField(null=True, blank=True, editable=False)
    
    def __str__(self):
        return f"Author: {self.author_nickname}"
    
class BookInventory(models.Model):
    # bi = Book Inventory
    bi_id = models.UUIDField(primary_key=True, null=False, editable=False, default=uuid.uuid1())
    # bi_sku = Stock Keeping Unit > link of  explanation: https://www.investopedia.com/terms/s/stock-keeping-unit-sku.asp
    bi_sku = models.CharField(max_length=16, blank=False, null=False, unique=True, verbose_name=_("SKU code:"), help_text=_("Enter the SKU (Stock keeping Unit) code, for that inventory"))
    bi_name = models.CharField(max_length=32, blank=False, null=False, verbose_name=_("Inventory name:"), help_text=_("Enter the inventory name"))
    bi_location = models.URLField(max_length=3120, blank=False, null=False, verbose_name=_("Inventory location link: "), help_text=_("Enter the inventory location link"))
    bi_description = models.JSONField(max_length=10000, blank=False, null=False, verbose_name=_("Inventory description:"), help_text=_("Please enter the inventory description as json data"))
    
    class Meta:
        verbose_name_plural = "Book Inventory"
        verbose_name = "Book"
        
    def __str__(self):
        return _("Inventory name: %(inv_name)s") % {'inv_name': self.bi_name}
    
class Publisher(models.Model):
    publisher_id = models.UUIDField(primary_key=True, null=False, editable=False, default=uuid.uuid4)
    publisher_name = models.CharField(max_length=255, null=False, blank=False, verbose_name="Publisher name", help_text="Enter the publisher name")
    # To be modified in the forms, divided into small fields
    publisher_address = models.JSONField(null=False, blank=False, verbose_name="Publisher address", help_text="Enter the address of the publisher")
    publisher_location = models.URLField(max_length=3000, blank=False, null=False, verbose_name="Publisher location", help_text="Enter the publisher location link")
    publisher_country = models.ForeignKey(Country, null=False, blank=False, verbose_name="Publisher country", help_text="Select ,the country of the publisher",on_delete=models.PROTECT)
    publisher_website = models.URLField(null=False, blank=False, verbose_name="Publisher website", help_text="Enter the website of the publisher")
    publisher_data = models.JSONField(null=True, blank=True, editable=False)
    
    def __str__(self):
        return f"Publisher: {self.publisher_name}"
    
    

class BookSeries(models.Model):
    series_id = models.UUIDField(primary_key=True, null=False, editable=False, default=uuid.uuid4)
    series_name = models.CharField(max_length=255, null=False, blank=False, verbose_name="Series name", help_text="Enter the series name")
    num_of_books = models.PositiveIntegerField(default=1, blank=False, null=False, verbose_name="Number of books", help_text="Enter the number of books in the series")
    series_description = models.TextField(max_length=10000, null=False, blank=False, verbose_name="Series description", help_text="Describe the series", default="This series is...")
    series_author = models.ManyToManyField(Author, blank=False, verbose_name="Series author", help_text="Select the author of the series")
    series_state = models.ForeignKey(State, null=False, blank=False, verbose_name="Series state", help_text="Select the state of this serious", on_delete=models.PROTECT, related_name="book_series_state")
    series_data = models.JSONField(null=True, blank=True, editable=False)
    
    def __str__(self):
        return f"Series: {self.series_name}"
    
    
class BookCopyType(models.Model):
    # bct = Book Copy Type
    bct_id = models.UUIDField(primary_key=True, null=False, editable=False, default=uuid.uuid4)
    bct_name = models.CharField(max_length=255, null=False, blank=False, verbose_name="Type name", help_text="Enter the book copy type name")
    bct_description = models.TextField(max_length=10000, null=False, blank=False, verbose_name="Copy type description", default="This book copy type is...", help_text="Describe this copy type")
    bct_data = models.JSONField(null=True, blank=True, editable=False)
    
    def __str__(self):
        return f"Copy Type: {self.bct_name}"
    
class Book(models.Model):
    book_id = models.UUIDField(primary_key=True, null=False, editable=False, default=uuid.uuid4)
    book_title = models.CharField(max_length=255, null=False, blank=False, verbose_name="Book title", help_text="Enter the book title")
    book_publication_date = models.DateField(null=False, blank=False, default=timezone.now, verbose_name="Publication date", help_text="Enter the publication date of the book")
    book_publication_number = models.PositiveIntegerField(null=False, blank=False, default=1, verbose_name="Publication number", help_text="Enter the publication number of the book")
    book_description = models.TextField(max_length=10000, null=False, blank=False, verbose_name="Book description", help_text="Describe the book", default="This book is talk")
    book_author = models.ManyToManyField(Author, blank=False)
    book_series = models.ForeignKey(BookSeries, null=True, blank=True, on_delete=models.SET_NULL, verbose_name="Book series", help_text="Select the series of this book if exists")
    book_copy_type = models.ManyToManyField(BookCopyType, blank=False, verbose_name=_("Book Format"))
    book_category = models.ManyToManyField(BookCategory, blank=False)
    # To be continue
    book_small_part = models.FileField(blank=False, null=False, verbose_name="Add trailer page", help_text="Add the file of trailer book page", upload_to=upload_to_book_file, validators=[validate_uploaded_file_extensions])
    book_quantity = models.PositiveIntegerField(default=0, null=False, blank=False,  verbose_name="Book quantity", help_text="Enter the quantity of the book")
    book_price = models.FloatField(blank=False, null=False, verbose_name="Book price", help_text="Enter the price of the book")
    book_inventory = models.ForeignKey(BookInventory, on_delete=models.DO_NOTHING, blank=False, null=True, verbose_name=_("Book Inventory: "), help_text=_("Select the book inventory"))
    book_data = models.JSONField(null=True, blank=True, editable=False)
    
    def __str__(self):
        authors = ""
        for author in self.book_author.all():
            authors += f"{author.author_nickname}, "
        return f"{self.book_title}| {authors}"
    
    def display_small_part_input(self):
        if self.book_small_part != "" and self.book_small_part != None:
            return format_html(f"""
                               <div class="file-to-display" style="--display-parent:flex;">
                                    <a class="btn btn-success form-control" href="{self.book_small_part.url}" target="blank">{_("Show & download book sample")}</a>
                               </div>
                               """)
        else:
            return format_html(f"""
                               <div class="file-to-display" style="--display-parent:none;">
                                    <a class="btn btn-success form-control" href="" target="blank">{_("Show & download book sample")}</a>
                               </div>
                               """)
    display_small_part_input.short_description = _('Display book sample')
    display_small_part_input.allow_tags = True
    
class BookImages(models.Model):
    # bi = book images
    bi_id = models.UUIDField(primary_key=True, null=False, editable=False, default=uuid.uuid4)
    bi_image_name = models.CharField(max_length=32, blank=False, null=False, verbose_name=_("Image name:"), help_text=_("Enter the image name"))
    bi_image = models.ImageField(upload_to=upload_to_book_images, validators=[book_image_width_height_validation],verbose_name=_("Image"), help_text=_("""
                                                                       Browse the image.\n
                                                                       The image size must be width 300px and height 449px.\n
                                                                       """))
    bi_book = models.ForeignKey(Book, on_delete=models.CASCADE, blank=False, null=False, verbose_name=_("Book: "), help_text=_("Select the book"))
    
    def __str__(self):
        return self.bi_image_name
    
    def image_tag(self):
        if self.bi_image != "":
            return format_html(f"""
                            <div class="image-to-zoom" style="--url: url({self.bi_image.url}); --zoom-x: 0%; --zoom-y: 0%; --display: none; --zoom-percentage: 200%;">
                                    <p style="--display-p:none;">The  dropped image will be displayed here</p>
                                    <img src={self.bi_image.url} style="--display-img:block"/>
                                </div>
                            """)
        else:
            return format_html("""
                            <div class="image-to-zoom" style="--url: url(); --zoom-x: 0%; --zoom-y: 0%; --display: none; --zoom-percentage: 200%;">
                                <p style="--display-p:block;">The  dropped image will be displayed here</p>
                                    <img src="" alt="empty" style="--display-img:none;" />
                                </div>
                            """)
    image_tag.short_description = _('Display image')
    image_tag.allow_tags = True
    
    
    
class BookMedia(models.Model):
    bm_id = models.UUIDField(primary_key=True,editable=False, null=False, default=uuid.uuid4)
    BOOK_MEDIA_TYPE = (("VL", _("Video as Link")), ("VN", _("Video upload")), ("FI", "File"), ("AL",_("ALL")),)
    bm_type = models.CharField(max_length=2, choices=BOOK_MEDIA_TYPE, verbose_name=_("Book media type"), help_text=_("Chose the boom media type, that  you want to add"))
    bm_book = models.ForeignKey(Book, on_delete=models.CASCADE, blank=False,null=False, verbose_name=_("Book"), help_text=_("Select the book"))
    bm_video = models.FileField(blank=True, null=True, upload_to=upload_to_book_media, validators=[validate_uploaded_file_video], verbose_name=_("Book video"), help_text=_("""
                                                                   Browse the video.\n
                                                                   The video extension must be one of the following (mp4, wmv, flv)."""))
    bm_video_link = models.URLField(verbose_name=_("Video URL"), help_text=_("Insert the video url"), blank=True, null=True)
    bm_file = models.FileField(upload_to=upload_to_book_media, verbose_name=_("Book file"), blank=True, null=True, help_text=_("Browse any file"))
    
    def __str__(self):
        return self.bm_type
    
    def get_bm_type_text(self):
        # this method return the text for the book media type key
        for type in self.BOOK_MEDIA_TYPE:
            if self.bm_type == type[0]:
                return type[1]
    
    def clean(self):
        
        if self.bm_file == None and  self.bm_video == None and self.bm_video_link == None:
            raise ValidationError(_("At least one media type (video link, video file, or file) should be selected."))
        if (self.bm_file != None and self.bm_file != "") and self.bm_type != "FI" and self.bm_type !="AL":
            raise ValidationError({'bm_video_link': [_(u"Invalid file type \"%(type)s\".") % {'type': self.get_bm_type_text()}, _(u"You should select the correct file type, before uploading it (File).")]})
            
        if (self.bm_video != None and self.bm_video != "") and self.bm_type != "VN" and self.bm_type !="AL":
            raise ValidationError({'bm_video_link': [_(u"Invalid file type \"%(type)s\".") % {'type': self.get_bm_type_text()}, _(u"You should select the correct file type, before uploading it (Video upload).")]})
            
        if (self.bm_video_link != None and self.bm_video_link != "") and self.bm_type != "VL" and self.bm_type !="AL":
            raise ValidationError({'bm_video_link': [_(u"Invalid file type \"%(type)s\".") % {'type': self.get_bm_type_text()}, _(u"You should select the correct file type, before uploading it (Video as Link).")]})
        
        if self.bm_type == "AL" and (self.bm_video == "" or self.bm_video_link == "" or self.bm_file == ""):
            raise ValidationError([_(u"Invalid file type \"%(type)s\".") % {'type': self.get_bm_type_text()}, _(u"If you select the \"All\" choice from Book media type, you should fill all the below fields")])
        
        return super().clean()
    
    def display_book_file_input(self):
        if self.bm_file != "" and self.bm_file != None:
            return format_html(f"""
                               <div class="file-to-display" style="--display-parent:flex;">
                                    <a class="btn btn-success form-control" href="{self.bm_file.url}" target="blank">{_("Show & download book file")}</a>
                               </div>
                               """)
        else:
            return format_html(f"""
                               <div class="file-to-display" style="--display-parent:none;">
                                    <a class="btn btn-success form-control" href="" target="blank">{_("Show & download book file")}</a>
                               </div>
                               """)
    display_book_file_input.short_description = _('Display book file')
    display_book_file_input.allow_tags = True
    
    def display_book_video_input(self):
        if self.bm_video != "" and self.bm_video != None:
            return format_html(f"""
                               <div class="file-to-display" style="--display-parent:flex;">
                                    <a class="btn btn-success form-control" href="{self.bm_video.url}" target="blank">{_("Show & download book video")}</a>
                               </div>
                               """)
        else:
            return format_html(f"""
                               <div class="file-to-display" style="--display-parent:none;">
                                    <a class="btn btn-success form-control" href="" target="blank">{_("Show & download book video")}</a>
                               </div>
                               """)
    display_book_video_input.short_description = _('Display book video')
    display_book_video_input.allow_tags = True

