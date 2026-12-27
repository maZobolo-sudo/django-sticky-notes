"""Forms used to create and edit notes."""
from django import forms

from .models import Note


class NoteForm(forms.ModelForm):
    """Validate only the fields users may edit."""

    class Meta:
        model = Note
        fields = ["title", "content"]
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "Note title"}),
            "content": forms.Textarea(attrs={"rows": 7}),
        }
