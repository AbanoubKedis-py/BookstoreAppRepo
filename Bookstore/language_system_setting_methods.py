import os, json

def create_get_update_delete_language_from_json_file(path, language_dict=None,language_key=None, language_name=None, create=False, update=False, get_data=False, delete = False):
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
            get_language_dict[f"{language_key}"] = language_name
            with open(path, 'w') as file_json:
                json.dump(language_dict, file_json)
                file_json.close()
        elif delete:
            get_language_dict = {}
            with open(path, 'r') as file_json:
                get_language_dict = json.load(file_json)
                file_json.close()
            get_language_dict = get_language_dict.pop(f"{language_key}")
            with open(path, 'w') as file_json:
                json.dump(language_dict, file_json)
                file_json.close()
    else:
        if create:
            with open(path, 'w') as file_json:
                json.dump(language_dict, file_json)
                file_json.close()
        else:
            return None
        
      