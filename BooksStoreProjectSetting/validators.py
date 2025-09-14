from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

def validate_aa_level_must_be_1(value):
    # aa = admin area
    print("value: ",value)
    if value.aat_level != 1:
        raise ValidationError(_("Value (%(value)d) is not valid. The admin area type level must be 1.") % {"value": value})