"""
URL configuration for Bookstore project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include, re_path
from django.conf import settings
from django.conf.urls.static import static
from debug_toolbar.toolbar import debug_toolbar_urls
from django.conf.urls.i18n import i18n_patterns
from django.utils.translation import gettext_lazy as _
from django.views.static import serve

# Imports from the BooksStoreProjectSetting
# Admin Area fro addresses
from BooksStoreProjectSetting.admin import bookstore_project_setting_addresses_admin_area

urlpatterns = [
    path("i18n/", include("django.conf.urls.i18n"), name="set_language"),
]

urlpatterns +=  i18n_patterns(
    path("admin/", admin.site.urls, name="admin"),
    path("admin-addresses/", bookstore_project_setting_addresses_admin_area.urls, name="admin_addresses"),
    path("", include("BookstoreApp.urls")),
    path("payments/", include("Payments.urls")),
    path("users/", include("Users.urls")),
    path("app-settings/", include("BooksStoreProjectSetting.urls")),
    path("__reload__/", include("django_browser_reload.urls")),
)




# if we are in the developer mode
if settings.DEBUG:
    urlpatterns+= debug_toolbar_urls()
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
else:
    # we are in production mode
    urlpatterns += [
        re_path(r'^media/(?P<path>.*)$', serve,{'document_root': settings.MEDIA_ROOT}),
        re_path(r'^static/(?P<path>.*)$', serve,{'document_root': settings.STATIC_ROOT}),
    ]
    

    
if 'rosetta' in settings.INSTALLED_APPS:
    urlpatterns += [
        re_path(r'^rosetta/', include('rosetta.urls'), name="rosetta")
    ]
    
