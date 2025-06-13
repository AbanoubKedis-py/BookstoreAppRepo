from celery import shared_task
from .models import OTPVerifications
from django.core.cache import cache

@shared_task
def make_otp_status_cancelled_after_interval(otp_db_pk, otp_cache_key):
    # get OTPVerifications instance using pk
    otp_verification_instance = OTPVerifications.objects.get(otp_secret_key_id=otp_db_pk)
    if otp_verification_instance.otp_status == "hold":
        otp_verification_instance.otp_status = "cancelled"
        otp_verification_instance.save()
    else:
        del otp_verification_instance
    # delete the otp from cache
    cache.delete(otp_cache_key)