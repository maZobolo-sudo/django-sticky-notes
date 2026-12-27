"""Views for the four CRUD operations."""
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from .forms import NoteForm
from .models import Note


def note_list(request):
    """Display all saved notes."""
    return render(request, "notes/note_list.html", {
        "notes": Note.objects.all(),
    })


def note_detail(request, pk):
    """Display a single note, or return 404 if it does not exist."""
    note = get_object_or_404(Note, pk=pk)
    return render(request, "notes/note_detail.html", {"note": note})


@require_http_methods(["GET", "POST"])
def note_create(request):
    """Show the form and save a new note after validation."""
    form = NoteForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        note = form.save()
        return redirect("note_detail", pk=note.pk)
    return render(request, "notes/note_form.html", {"form": form})


@require_http_methods(["GET", "POST"])
def note_update(request, pk):
    """Display an existing note in an editable form."""
    note = get_object_or_404(Note, pk=pk)
    data = request.POST if request.method == "POST" else None
    form = NoteForm(data, instance=note)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("note_detail", pk=note.pk)
    return render(request, "notes/note_form.html", {"form": form})


@require_http_methods(["GET", "POST"])
def note_delete(request, pk):
    """Confirm deletion on GET; delete only after a POST request."""
    note = get_object_or_404(Note, pk=pk)
    if request.method == "POST":
        note.delete()
        return redirect("note_list")
    return render(request, "notes/note_confirm_delete.html", {"note": note})
