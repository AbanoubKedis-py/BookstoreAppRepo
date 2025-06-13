from import_export.forms import ImportForm, ConfirmImportForm
from django import forms
from .models import Author, BookImages, BookMedia, Book

# class CustomImportForm(ImportForm):
#     author = forms.ModelChoiceField(
#         queryset=Author.objects.all(),
#         required=True)
    

# class CustomConfirmImportForm(ConfirmImportForm):
#     author = forms.ModelChoiceField(
#         queryset=Author.objects.all(),
#         required=True)



class BookImagesInput(forms.ModelForm):
    class Meta:
        model = BookImages
        fields = ('__all__')
        widgets = {
            # specify the image extension in open window
            # 'bi_image': forms.FileInput(attrs={'class':"display-none"},),
            'bi_image': forms.FileInput(attrs={'class':"file-upload", 'accept': "image/*"}),
            
        }
        
class BookMediaInputs(forms.ModelForm):
    class Meta:
        model = BookMedia
        fields = ('__all__')
        widgets  = {
            'bm_file': forms.FileInput(attrs={'class':"file-upload"}),
            'bm_video': forms.FileInput(attrs={'class':"file-upload", 'accept':"video/*"}),
            'bm_video_link': forms.TextInput(),
        }
        
class BookSampleFile(forms.ModelForm):
    class Meta:
        model: Book
        fields = ('__all__')
        widgets = {
            'book_small_part': forms.FileInput(attrs={'class':"file-upload", 'accept':"/.pdf"}),
        }
        