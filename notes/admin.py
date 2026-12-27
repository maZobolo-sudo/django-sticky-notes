"""Register notes in Django's optional admin interface."""
from django.contrib import admin

from .models import Note

admin.site.register(Note)
