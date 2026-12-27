"""Tests of the sticky notes model, form, routes and CRUD workflow."""
from datetime import timedelta

from django.test import Client, TestCase
from django.urls import resolve, reverse
from django.utils import timezone

from . import views
from .forms import NoteForm
from .models import Note


class NoteModelTests(TestCase):
    """Check the persisted data and model behaviour."""

    def setUp(self):
        self.note = Note.objects.create(
            title="Original", content="Example note content"
        )

    def test_note_title_and_content(self):
        saved_note = Note.objects.get(pk=self.note.pk)
        self.assertEqual(saved_note.title, "Original")
        self.assertEqual(saved_note.content, "Example note content")

    def test_string_representation(self):
        self.assertEqual(str(self.note), "Original")

    def test_title_max_length(self):
        self.assertEqual(Note._meta.get_field("title").max_length, 100)

    def test_timestamps_are_created(self):
        self.assertIsNotNone(self.note.created_at)
        self.assertIsNotNone(self.note.updated_at)
        self.assertGreaterEqual(self.note.updated_at, self.note.created_at)

    def test_saving_updates_timestamp(self):
        old_time = timezone.now() - timedelta(days=1)
        Note.objects.filter(pk=self.note.pk).update(updated_at=old_time)
        self.note.refresh_from_db()
        original_created = self.note.created_at
        self.note.title = "Updated"
        self.note.save()
        self.note.refresh_from_db()
        self.assertGreater(self.note.updated_at, old_time)
        self.assertEqual(self.note.created_at, original_created)

    def test_notes_ordered_by_most_recent_update(self):
        newer = Note.objects.create(title="Recent", content="Newer note")
        old_time = timezone.now() - timedelta(days=1)
        Note.objects.filter(pk=self.note.pk).update(updated_at=old_time)
        self.assertEqual(
            list(Note.objects.values_list("pk", flat=True)),
            [newer.pk, self.note.pk],
        )


class NoteFormTests(TestCase):
    """Test form inputs independently of HTTP requests."""

    def test_valid_form_saves_note(self):
        form = NoteForm({"title": "Study", "content": "Review Django"})
        self.assertTrue(form.is_valid(), form.errors)
        note = form.save()
        self.assertEqual(Note.objects.get(pk=note.pk).title, "Study")

    def test_title_required(self):
        form = NoteForm({"title": "", "content": "Text"})
        self.assertFalse(form.is_valid())
        self.assertIn("title", form.errors)

    def test_content_required(self):
        form = NoteForm({"title": "Title", "content": ""})
        self.assertFalse(form.is_valid())
        self.assertIn("content", form.errors)

    def test_whitespace_only_title_rejected(self):
        form = NoteForm({"title": "   ", "content": "Text"})
        self.assertFalse(form.is_valid())
        self.assertIn("title", form.errors)

    def test_title_at_length_limit(self):
        form = NoteForm({"title": "A" * 100, "content": "Text"})
        self.assertTrue(form.is_valid(), form.errors)

    def test_title_over_length_limit(self):
        form = NoteForm({"title": "A" * 101, "content": "Text"})
        self.assertFalse(form.is_valid())
        self.assertIn("title", form.errors)

    def test_edit_form_updates_existing_note(self):
        note = Note.objects.create(title="Before", content="Text")
        form = NoteForm(
            {"title": "After", "content": "New text"}, instance=note
        )
        self.assertTrue(form.is_valid(), form.errors)
        result = form.save()
        self.assertEqual(result.pk, note.pk)
        note.refresh_from_db()
        self.assertEqual(note.title, "After")
        self.assertEqual(note.content, "New text")
        self.assertEqual(Note.objects.count(), 1)


class NoteURLTests(TestCase):
    """Confirm that named routes resolve to the intended views."""

    def test_list_route(self):
        self.assertEqual(reverse("note_list"), "/")
        self.assertIs(resolve(reverse("note_list")).func, views.note_list)

    def test_create_route(self):
        url = reverse("note_create")
        self.assertEqual(url, "/notes/new/")
        self.assertIs(resolve(url).func, views.note_create)

    def test_detail_route(self):
        url = reverse("note_detail", args=[7])
        self.assertEqual(url, "/notes/7/")
        self.assertIs(resolve(url).func, views.note_detail)
        self.assertEqual(resolve(url).kwargs["pk"], 7)

    def test_update_route(self):
        url = reverse("note_update", args=[7])
        self.assertEqual(url, "/notes/7/edit/")
        self.assertIs(resolve(url).func, views.note_update)

    def test_delete_route(self):
        url = reverse("note_delete", args=[7])
        self.assertEqual(url, "/notes/7/delete/")
        self.assertIs(resolve(url).func, views.note_delete)


class NoteViewTests(TestCase):
    """Exercise actual HTTP requests, templates and database changes."""

    def setUp(self):
        self.note = Note.objects.create(
            title="Original", content="Example note content"
        )

    def detail_url(self):
        return reverse("note_detail", args=[self.note.pk])

    def update_url(self):
        return reverse("note_update", args=[self.note.pk])

    def delete_url(self):
        return reverse("note_delete", args=[self.note.pk])

    def test_list_displays_note(self):
        response = self.client.get(reverse("note_list"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "notes/note_list.html")
        self.assertContains(response, "Original")

    def test_empty_list(self):
        Note.objects.all().delete()
        self.assertContains(
            self.client.get(reverse("note_list")), "No notes"
        )

    def test_detail_displays_title_and_content(self):
        response = self.client.get(self.detail_url())
        self.assertTemplateUsed(response, "notes/note_detail.html")
        self.assertContains(response, "Original")
        self.assertContains(response, "Example note content")

    def test_create_form_displayed(self):
        response = self.client.get(reverse("note_create"))
        self.assertTemplateUsed(response, "notes/note_form.html")
        self.assertContains(response, "Save note")

    def test_create_note_and_redirect(self):
        response = self.client.post(
            reverse("note_create"),
            {"title": "New", "content": "Remember this"},
        )
        note = Note.objects.get(title="New")
        self.assertEqual(note.content, "Remember this")
        self.assertRedirects(
            response, reverse("note_detail", args=[note.pk])
        )

    def test_invalid_create_does_not_save(self):
        response = self.client.post(
            reverse("note_create"), {"title": "", "content": "Text"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("title", response.context["form"].errors)
        self.assertEqual(Note.objects.count(), 1)

    def test_update_form_prepopulated(self):
        response = self.client.get(self.update_url())
        self.assertTemplateUsed(response, "notes/note_form.html")
        self.assertEqual(response.context["form"].instance, self.note)
        self.assertContains(response, "Original")

    def test_update_note_and_redirect(self):
        response = self.client.post(
            self.update_url(), {"title": "Changed", "content": "Edited"}
        )
        self.assertRedirects(response, self.detail_url())
        self.note.refresh_from_db()
        self.assertEqual(self.note.title, "Changed")
        self.assertEqual(self.note.content, "Edited")
        self.assertEqual(Note.objects.count(), 1)

    def test_invalid_update_preserves_record(self):
        response = self.client.post(
            self.update_url(), {"title": "", "content": "Edited"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("title", response.context["form"].errors)
        self.note.refresh_from_db()
        self.assertEqual(self.note.title, "Original")
        self.assertEqual(self.note.content, "Example note content")

    def test_delete_confirmation_does_not_delete(self):
        response = self.client.get(self.delete_url())
        self.assertTemplateUsed(response, "notes/note_confirm_delete.html")
        self.assertContains(response, "Delete note?")
        self.assertTrue(Note.objects.filter(pk=self.note.pk).exists())

    def test_delete_post_removes_note(self):
        response = self.client.post(self.delete_url())
        self.assertRedirects(response, reverse("note_list"))
        self.assertFalse(Note.objects.filter(pk=self.note.pk).exists())

    def test_missing_note_returns_404(self):
        for name in ("note_detail", "note_update", "note_delete"):
            with self.subTest(route=name):
                url = reverse(name, args=[99999])
                self.assertEqual(self.client.get(url).status_code, 404)

    def test_unsupported_methods_rejected(self):
        for url in (
            reverse("note_create"), self.update_url(), self.delete_url()
        ):
            with self.subTest(url=url):
                self.assertEqual(self.client.put(url).status_code, 405)
        self.assertTrue(Note.objects.filter(pk=self.note.pk).exists())

    def test_csrf_protection(self):
        client = Client(enforce_csrf_checks=True)
        for url in (
            reverse("note_create"), self.update_url(), self.delete_url()
        ):
            with self.subTest(url=url):
                response = client.post(
                    url, {"title": "Test", "content": "No token"}
                )
                self.assertEqual(response.status_code, 403)
        self.assertEqual(Note.objects.count(), 1)

    def test_html_is_escaped_in_notes(self):
        self.note.content = "<script>alert('test')</script>"
        self.note.save()
        response = self.client.get(self.detail_url())
        self.assertContains(response, "&lt;script&gt;")
        self.assertNotContains(
            response, "<script>alert('test')</script>"
        )
