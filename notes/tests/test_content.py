from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from notes.models import Note
from notes.forms import NoteForm


User = get_user_model()


class TestDetailPage(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.author = User.objects.create(username='PlayerOne')
        cls.note = Note.objects.create(
            title='Title',
            text='Text',
            author=cls.author,
            slug='unique_slug'
        )
        cls.author2 = User.objects.create(username='PlayerTwo')
        cls.note2 = Note.objects.create(
            title='Title',
            text='Text',
            author=cls.author,
            slug='unique_slug2'
        )

    def test_authorized_client_has_add_form(self):
        self.client.force_login(self.author)
        response = self.client.get(reverse('notes:add'))
        self.assertIn('form', response.context)

    def test_authorized_client_has_edit_form(self):
        self.client.force_login(self.author)
        response = self.client.get(
            reverse('notes:edit', args=(self.note.slug,))
        )
        self.assertIn('form', response.context)

    def test_author_can_see_only_his_notes(self):
        self.client.force_login(self.author)
        response = self.client.get(
            reverse('notes:list')
        )
        self.assertIn('object_list', response.context)
        all_notes = response.context['object_list']
        all_authors = [i.author for i in all_notes]
        self.assertEqual(
            all_authors,
            [self.author for _ in range(len(all_authors))]
        )
