from django.urls import path
# to add the static dire of the project to the main setting file
from django.conf import settings
from django.conf.urls.static import static
# add some views
# from .views import bookstore_home
from .views import BookstoreHome, AboutUsPage, AddBooksFromExcelAdmin

app_name = "BookstoreApp"

urlpatterns = [
    # path("",bookstore_home, name="home_page"),
    path("",BookstoreHome.as_view(), name="home_page"),
    path("about-us/", AboutUsPage.as_view(), name="about_us"),
    # 
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0])
