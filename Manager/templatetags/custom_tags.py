from django import template

register = template.Library()

@register.simple_tag
def status_color(state):
    """
    Returns the Bootstrap color class based on the payment state.
    """
    if state == 'Impayée':
        return 'danger'  # Red color for unpaid
    elif state == 'Cash':
        return 'success'  # Green color for cash payment
    elif state == 'Électronique':
        return 'info'  # Blue color for electronic payment
    else:
        return 'secondary'  # Default color if state is not recognized
