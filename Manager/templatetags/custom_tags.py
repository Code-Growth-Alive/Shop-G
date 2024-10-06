from django import template

register = template.Library()

@register.simple_tag
def status_color(state):
    if state == 'Impayée':
        color = 'danger'
    elif state == 'Cash':
        color = 'success'
    else:
        color = 'info'
    return color
