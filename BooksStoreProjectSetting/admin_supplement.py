from django.utils.translation import gettext_lazy as _
from django.core.cache import cache


def return_translations_fields_to_fieldsets(translation_fields_is_exists=False, fieldsets_tuple=tuple, translation_fields_list=list, translation_fields_description=str, translation_fields_classes=list):
    """
    This function will return only the translation fields if they are available in the
    the django internationalization inside the project
    translation fields actually in db is only one field named i18n (stand for internationalization), which store the translated values of pre-specified fields
    ex: country_name_it --> the translated value to italian language of field called country_name

    Args:
        translation_fields_is_exists (bool, optional): base on that param value the function will return the translation fields (if true), or return only the main fields
        fieldsets_tuple (tuple, optional): it will store the tuple if existing main fields.
        translation_fields_list (list, optional): will take a list of fields specified to be translated their values.
        translation_fields_description (str, optional): a prefe description for those fields.
        translation_fields_classes (list, optional): take a list of additional class for the frontend.

    Returns:
        tuple: a list of main fields and translation fields together or only the main fields
    """
    # cast the translation fields tuple to a list so we can append the translation fields
    fieldsets_tuple = list(fieldsets_tuple)
    # check if the translation fields are not existed yet
    if len(fieldsets_tuple) < 2:
        # check if the translation fields are requested
        if translation_fields_is_exists:
            # create a tuple of those fields
            translation_fields_tuple = (
                _("Translation fields"), {
                    "fields": [f'{field}_{language[0:2]}' for field in translation_fields_list for language in cache.get("supported_language_dictionary").keys()],
                    "description": translation_fields_description,
                    "classes": translation_fields_classes,
                }
            )
            # append them to the main tuple
            fieldsets_tuple.append(translation_fields_tuple)
            # return that tuple
            return tuple(fieldsets_tuple)
        else:
            # return only the main fields tuple
            return tuple(fieldsets_tuple)
    # the translation fields already exist
    else:
        # so return them
        return tuple(fieldsets_tuple)