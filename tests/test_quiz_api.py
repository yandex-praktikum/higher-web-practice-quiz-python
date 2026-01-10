import json

import pytest
from django.urls import reverse

from quiz.models import Question


def _post_json(client, url: str, payload: dict) -> object:
    """Отправляет POST-запрос с JSON-телом."""

    return client.post(url, data=json.dumps(payload), content_type='application/json')


def _put_json(client, url: str, payload: dict) -> object:
    """Отправляет PUT-запрос с JSON-телом."""

    return client.put(url, data=json.dumps(payload), content_type='application/json')


@pytest.mark.django_db
class TestQuizAPI:
    """Тесты API для Quiz (CRUD + поиск + random_question)."""

    def test_quiz_crud_and_search(self, client) -> None:
        """Проверяет CRUD для квиза и поиск квизов по части названия (/by_title)."""

        create_url = reverse('quiz-list-create')
        resp = _post_json(client, create_url, {'title': 'ТестКвиз', 'description': 'Описание'})
        assert resp.status_code == 201
        quiz_id = resp.json()['id']

        list_url = reverse('quiz-list-create')
        resp = client.get(list_url)
        assert resp.status_code == 200
        assert any(x['id'] == quiz_id for x in resp.json())

        detail_url = reverse('quiz-detail', kwargs={'id': quiz_id})
        resp = client.get(detail_url)
        assert resp.status_code == 200
        assert resp.json()['title'] == 'ТестКвиз'

        resp = _put_json(client, detail_url, {'title': 'ТестКвизОбновлён', 'description': 'Новое'})
        assert resp.status_code == 200
        assert resp.json()['title'] == 'ТестКвизОбновлён'

        by_title_url = reverse('quiz-by-title', kwargs={'title': 'квиз'})
        resp = client.get(by_title_url)
        assert resp.status_code == 200
        assert any('квиз' in x['title'].casefold() for x in resp.json())

        resp = client.delete(detail_url)
        assert resp.status_code == 204

        resp = client.get(detail_url)
        assert resp.status_code == 404

    def test_random_question_404_when_quiz_has_no_questions(self, client, quiz) -> None:
        """Проверяет, что /random_question возвращает 404, если в квизе нет вопросов."""

        url = reverse('quiz-random-question', kwargs={'id': quiz.id})
        resp = client.get(url)
        assert resp.status_code == 404

    def test_random_question_success(self, client, quiz, category) -> None:
        """Проверяет, что /random_question возвращает вопрос, если в квизе есть хотя бы один."""

        q = Question.objects.create(
            quiz=quiz,
            category=category,
            text='Q',
            description='',
            options=['a', 'b'],
            correct_answer='a',
            explanation='',
            difficulty='easy',
        )

        url = reverse('quiz-random-question', kwargs={'id': quiz.id})
        resp = client.get(url)
        assert resp.status_code == 200
        assert resp.json()['id'] == q.id
        assert resp.json()['quiz'] == quiz.id

    def test_delete_quiz_cascades_questions_in_api(self, client, quiz, category) -> None:
        """Проверяет, что удаление квиза через API приводит к каскадному удалению его вопросов."""

        q = Question.objects.create(
            quiz=quiz,
            category=category,
            text='Q',
            description='',
            options=['a', 'b'],
            correct_answer='a',
            explanation='',
            difficulty='easy',
        )

        delete_url = reverse('quiz-detail', kwargs={'id': quiz.id})
        resp = client.delete(delete_url)
        assert resp.status_code == 204

        question_detail = reverse('question-detail', kwargs={'id': q.id})
        resp = client.get(question_detail)
        assert resp.status_code == 404
