from typing import Any
from django import forms
from dal import autocomplete
from .models import DefaultTextInWebpage, WebSiteImages, AdminAreaType, AdminArea


class DefaultTextInWebpageForm(forms.ModelForm):
    class Meta:
        model = DefaultTextInWebpage
        fields = ('__all__')
        widgets = {
            'wpn': autocomplete.ModelSelect2(url="BSPS:wpn-autocomplete-dtw"),
            # specify the image extension in open window and remove the current image url 
            'dtw_illustration_image': forms.FileInput(attrs={'accept':'image/.png',  'class':"file-upload"}),
        }
        
        
class WebSiteImagesFrom(forms.ModelForm):
    class Meta:
        model = WebSiteImages
        fields = ('__all__')
        widgets = {
            'wpn': autocomplete.ModelSelect2(url="BSPS:wpn-autocomplete-dtw"),
        }
        
class AdminAreaTypeForm(forms.ModelForm):
    class Meta:
        model = AdminAreaType
        fields = ('__all__')
        widgets = {
            "aat_level": forms.NumberInput(attrs={'min': '1', 'max':4, 'step': 1, "onInput": "inputNumberRangeNotExceed('id_aat_level', 1, 4)"}),
            "aat_name": forms.TextInput(attrs={"onInput": "copyInputTextValueTo('id_aat_name','id_aat_name_en')"}),
            "aat_description": forms.Textarea(attrs={"class":"vLargeTextField","onInput": "copyInputTextValueTo('id_aat_description','id_aat_description_en')"}),
        }
        
class AdminAreaForm(forms.ModelForm):
    class Meta:
        model = AdminArea
        fields = ('__all__')
        widgets = {
            "aa_name": forms.TextInput(attrs={"onInput": "copyInputTextValueTo('id_aa_name','id_aa_name_en')"}),
            "aa_local_name": forms.TextInput(attrs={"onInput": "copyInputTextValueTo('id_aa_local_name','id_aa_local_name_en')"}),
            "aa_description": forms.Textarea(attrs={"class":"vLargeTextField","onInput": "copyInputTextValueTo('id_aa_description','id_aa_description_en')"}),
            "aa_type": autocomplete.ModelSelect2(url="BSPS:admin-area-type-reduced-on-parent-selected", forward=["aa_parent"])
        }

    


# class TextInTheWebForm(forms.ModelForm):
#     supported_lung = TextInTheWebManger()
#     language = forms.ChoiceField(label="Select language" ,help_text="Select the langues of this text", choices=supported_lung.get_languages_dictionary)
#     test = None
#     text = forms.CharField(label="Text", help_text="Write the text here", widget=forms.Textarea(attrs={'type':'textarea', 'col':"10", 'row':"5", 'value':test}))
#     class Meta:
#         model = TextInTheWeb
#         fields = ("wpn","ttw_title","ttw_description","language", "text")
        
    
#     def get_initial_for_field(self, field, field_name):
#         self.test = self.get_instance_id()
        
#         print("self.test: ", self.test)
#         # return a default text value of language english
#         if field_name == 'text':
#             key_list = [key for key in dict(self.fields['language'].choices).keys()]
#             # if the self.instance.ttw_text is non empty
#             if self.instance.ttw_text is not None:
#                 return self.instance.ttw_text[f"{key_list[0]}"]
#         if field_name == "language":
#             # adding the htmx attribute to change the value in the text field, by changing the language
#             field.widget.attrs.update({'hx-post':f"/app-settings/get_language/{self.get_instance_id()}/",'hx-trigger':"change",'hx-swap':"textContent",'hx-target':"#id_text"})
#         return super().get_initial_for_field(field, field_name)
    

    
#     def save(self, commit=True):
#         if self.instance.ttw_text is not None:
#             get_old_language_dictionary = self.instance.ttw_text
#             get_old_language_dictionary[self.cleaned_data["language"]] = self.cleaned_data["text"]
#             # commit = True
#             self.instance.ttw_text = get_old_language_dictionary
#         return super().save(commit)
    
    
#     def get_instance_id(self):
#         return self.instance.ttw_id
    
