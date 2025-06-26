
import pyotp
from datetime import datetime, timedelta


def create_otp_with_interval(interval=1):
    # totp = time based one-time password
    totp = pyotp.TOTP(pyotp.random_base32(), interval=interval*60)
    otp = totp.now()
    secret_key = totp.secret
    valid_til = str(datetime.now() + timedelta(minutes=interval))
    return {'otp':otp, 'secret_key':secret_key, 'valid_til':valid_til, 'interval':interval}

# this function create a new otp and send it by email, form email verification only

def get_object_or_none(object_id, class_obj):
    try:
        return class_obj.objects.get(pk=object_id)
    except:
        return None




    
    