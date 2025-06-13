from django.shortcuts import render
from django.http import HttpResponse

# Create your views here.
def app_setting(request):
    return render(request, "setting_index.html")




        
    