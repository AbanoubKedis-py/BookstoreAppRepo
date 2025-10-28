from modeltrans.fields import TranslationField
from modeltrans.translator import get_available_languages

def get_translatable_fields(model):
    """
    Return a list of field names that are marked for translation
    in a given Django model using django-modeltrans.

    This function inspects all model fields and collects the base
    field names specified inside each `TranslationField`. These are
    the fields that Modeltrans manages for multilingual translation.

    Args:
        model (django.db.models.Model):
            A Django model class that uses one or more
            `modeltrans.fields.TranslationField` instances.

    Returns:
        list[str]: A list of field names (as strings) that are marked
        as translatable in the model.

    Example:
        >>> from myapp.models import Product
        >>> get_translatable_fields(Product)
        ['name', 'description']

    Notes:
        - This function inspects model metadata via `model._meta.get_fields()`
          and identifies fields that are instances of `TranslationField`.
        - Each `TranslationField` exposes a `.fields` attribute containing
          the names of the original model fields it manages.
        - For more information, see:
          https://django-modeltrans.readthedocs.io/en/latest/usage.html#translationfield
    """
    fields = []
    for f in model._meta.get_fields():
        if isinstance(f, TranslationField):
            fields.extend(f.fields)
    return fields

from typing import List, Type
from django.db import models
from modeltrans.fields import TranslationField
from modeltrans.utils import get_available_languages


def get_translatable_field_with_language_code(model: Type[models.Model]) -> List[str]:
    """
    Return a list of translated field names suffixed with all available language codes
    for a given Django model that uses django-modeltrans.

    This function iterates through all `TranslationField` instances in the model
    and generates the fully qualified translated field names in the format:
    ``<base_field>_<language_code>``.

    Args:
        model (Type[models.Model]):
            A Django model class that defines one or more
            `modeltrans.fields.TranslationField` instances.

    Returns:
        list[str]:
            A list of field names combining each translatable field and every
            available language code, e.g.:
            ``['name_en', 'name_fr', 'description_en', 'description_fr']``.

    Example:
        >>> from myapp.models import Product
        >>> get_translatable_field_with_language_code(Product)
        ['name_en', 'name_fr', 'description_en', 'description_fr']

    Notes:
        - The function depends on `modeltrans.utils.get_available_languages(model)`
          to determine which languages are configured for the given model.
        - Each `TranslationField` has a `.fields` attribute listing the base
          model fields that are translatable.
        - For more information, see:
          https://django-modeltrans.readthedocs.io/en/latest/usage.html#translationfield

    See Also:
        - :func:`modeltrans.utils.get_available_languages`
        - :func:`get_translatable_fields`
    """
    fields: List[str] = []
    for f in model._meta.get_fields():
        if isinstance(f, TranslationField):
            for lang in get_available_languages(model):
                for field in f.fields:
                    fields.append(f"{field}_{lang}")
    return fields

