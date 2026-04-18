import os
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

# def validate_aa_level_must_be_1(value):
#     # aa = admin area
#     print("value: ",value)
#     if value.aat_level != 1:
#         raise ValidationError(_("Value (%(value)d) is not valid. The admin area type level must be 1.") % {"value": value})

def validate_image_extensions(value) :
    ext = os.path.splitext(value.name)[1]  # [0] returns path+filename
    valid_extensions = ['.jpg', '.png', '.jpeg']
    if not ext.lower() in valid_extensions :
        raise ValidationError('Unsupported file extension.')
    
# class ValidateAALevelMustBe:
#     def __init__(self, level_must_be: int):
#         self.level_must_be = level_must_be

#     def __call__(self, value):
#         aat_level = value.aat_level
#         if aat_level != self.level_must_be:
#             raise ValidationError(_("Value (%(value)d) is not valid. The type of this admin area must be of level (%(level)d)") % {"value": aat_level, "level":self.level_must_be})