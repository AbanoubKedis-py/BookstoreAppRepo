from __future__ import absolute_import, unicode_literals
import os
from celery import Celery
from django.conf import settings

# set the default Django settings module for the 'celery' program.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Bookstore.settings')

app = Celery('Bookstore')
# app.conf.enable_utc = False
# app.conf.update(timezone = "GMT+2")

#celery beat setting
# app.conf.beat_schedule = {
#     "update_otp_status_after_specific_time": {
#         'task': "Users.tasks.make_otp_status_cancelled_after_interval",
#     }
# }

# Using a string here means the worker don't have to serialize
# the configuration object to child processes.
# - namespace='CELERY' means all celery-related configuration keys
#   should have a `CELERY_` prefix.
app.config_from_object(settings, namespace='CELERY')

# Load task modules from all registered Django app configs.
app.autodiscover_tasks()


# @app.task(bind=True)
# def debug_task(self):
#     print('Request: {0!r}'.format(self.request))