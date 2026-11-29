from math import ceil

from django import template

register = template.Library()


@register.filter
def word_count(value):
    return len((value or "").split())


@register.filter
def reading_time(value):
    minutes = max(1, ceil(len((value or "").split()) / 200))
    ending = "минута" if minutes == 1 else "минути"
    return f"{minutes} {ending}"
