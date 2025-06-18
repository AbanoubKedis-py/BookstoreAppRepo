# here we add new filter to the django template tags
from django import template
register = template.Library()

@register.filter(name='split')
def split_string(value, key):
    return value.split(f"{key}")

@register.filter(name='hash')
def hash(h, key):
    return h[key]

@register.filter(name="range_to_list")
def range_to_list(value, max_iteration_num):
    return [x for x in range(value, max_iteration_num+1)]

@register.filter(name="subtract")
def range_to_list(value, subtract_by):
    return value - subtract_by

@register.filter(name="is_false")
def is_false(arg):
    if arg == False: return True

@register.filter(name="string_concatenate")
def string_concatenate(arg, value_to_concat):
    return str(arg) + str(value_to_concat)

@register.filter(name="return_list_from_string")
def return_list_from_string(arg, separator):
    return arg.split(separator)
    
    