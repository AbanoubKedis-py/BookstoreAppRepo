from django.urls import path
# to add the static dire of the project to the main setting file
from django.conf import settings
from django.conf.urls.static import static
# add some views
from .views import payment_home


urlpatterns = [
    path("",payment_home, name="payments"),
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[1])

