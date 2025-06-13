import os, json
from django.conf import settings


def create_get_update_delete_language_from_json_file(language_dict=None,language_key=None, language_name=None, create=False, update=False, get_data=False, delete = False):
    path = os.path.join(settings.BASE_DIR, "language_json/languages.json")
    if os.path.exists(path):
        if get_data:
            with open(path, 'r') as file_json:
                get_language_dict = json.load(file_json)
                file_json.close()
                return get_language_dict
        elif update:
            get_language_dict = {}
            with open(path, 'r') as file_json:
                get_language_dict = json.load(file_json)
                file_json.close()
            get_language_dict[language_key] = language_name
            with open(path, 'w') as file_json:
                json.dump(get_language_dict, file_json, ensure_ascii=False)
                file_json.close()
        elif delete:
            get_language_dict = {}
            with open(path, 'r') as file_json:
                get_language_dict = json.load(file_json)
                file_json.close()
            get_language_dict.pop(f"{language_key}")
            with open(path, 'w') as file_json:
                json.dump(get_language_dict, file_json, ensure_ascii=False)
                file_json.close()
    else:
        if create:
            with open(path, 'w') as file_json:
                json.dump(get_language_dict, file_json, ensure_ascii=False)
                file_json.close()
        else:
            return None
        
        
# def language_json_file_is_null():
#     path = os.path.join(settings.BASE_DIR, "language_json/languages.json")
#     if os.path.exists(path):
#         language_dict = {}
#         for language in SupportedLanguages.objects.all():
#             language_dict[language.language_slug[0:2]] = language.language_name
#         with open(path, 'w') as file_json:
#             json.dump(language_dict, file_json)
#             file_json.close()
#             return len(language_dict) == 0
#     else:
#         return True