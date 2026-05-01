from unittest import skip
from http import HTTPStatus

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from notes.models import Note


User = get_user_model()


class TestRoutes(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.author = User.objects.create(username='PlayerOne')
        cls.not_author = User.objects.create(username='PlayerTwo')
        cls.note = Note.objects.create(
            title='Title',
            text='Text',
            author=cls.author,
        )

    def test_pages_availability(self):
        urls = (
            'notes:home',
            'users:login',
            'users:signup',
        )
        for name in urls:
            with self.subTest(name=name):
                url = reverse(name,)
                response = self.client.get(url)
                self.assertEqual(response.status_code, HTTPStatus.OK)

    def test_redirect_for_anonimus_client(self):
        login_url = reverse('users:login')
        url_names = (
            'notes:list',
            'notes:add',
            'notes:success',
        )
        for name in url_names:
            with self.subTest(name=name):
                url = reverse(name)
                redirect_url = f'{login_url}?next={url}'
                response = self.client.get(url)
                self.assertRedirects(response, redirect_url)

    def test_availability_for_authorized_user(self):
        self.client.force_login(self.not_author)
        url_names = (
            'notes:list',
            'notes:add',
            'notes:success',
        )
        for name in url_names:
            with self.subTest(name=name):
                response = self.client.get(reverse(name))
                self.assertEqual(response.status_code, HTTPStatus.OK)

    def test_availability_for_edit_delete_and_detail(self):
        user_statuses = (
            (self.author, HTTPStatus.OK),
            (self.not_author, HTTPStatus.NOT_FOUND)
        )
        for user, status in user_statuses:
            self.client.force_login(user)
            for name in ('notes:edit', 'notes:delete', 'notes:detail'):
                with self.subTest(user=user, name=name):
                    url = reverse(name, args=(self.note.slug,))
                    response = self.client.get(url)
                    self.assertEqual(response.status_code, status)
