import json


def bind_status_descriptions(field, choices_cls, target_id, empty_text='No description available.'):
    """
    Attaches status descriptions and a target element selector to a Django form ChoiceField.
    Expects `choices_cls` to implement `get_description(value)`.
    """
    descriptions = {
        choice.value: str(choices_cls.get_description(choice.value))
        for choice in choices_cls
    }
    field.widget.attrs.update({
        'data-status-descriptions': json.dumps(descriptions),
        'data-description-target': f'#{target_id}',
        'data-empty-description': str(empty_text),
    })