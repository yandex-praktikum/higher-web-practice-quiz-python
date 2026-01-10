import json

import pytest
from django.urls import reverse


def _post_json(client, url: str, payload: dict) -> object:
    """Отправляет POST-запрос с JSON-телом."""

    return client.post(url, data=json.dumps(payload), content_type='application/json')


def _put_json(client, url: str, payload: dict) -> object:
    """Отправляет PUT-запрос с JSON-телом."""

    return client.put(url, data=json.dumps(payload), content_type='application/json')


@pytest.mark.django_db
class TestQuestionAPI:
    """Тесты API для Question (CRUD + by_text + check)."""

    def test_question_crud_and_special_endpoints(self, client, quiz, category) -> None:
        """Проверяет полный цикл CRUD вопроса и спец-ручки поиска по тексту и проверки ответа."""

        create_url = reverse('question-list-create')
        resp = _post_json(
            client,
            create_url,
            {
                'quiz': quiz.id,
                'category': category.id,
                'text': 'Сколько будет 2+2?',
                'description': 'Простой тест',
                'options': ['3', '4', '5'],
                'correct_answer': '4',
                'explanation': '2+2=4',
                'difficulty': 'easy',
            },
        )
        assert resp.status_code == 201
        q_id = resp.json()['id']

        list_url = reverse('question-list-create')
        resp = client.get(list_url)
        assert resp.status_code == 200
        assert any(x['id'] == q_id for x in resp.json())

        detail_url = reverse('question-detail', kwargs={'id': q_id})
        resp = client.get(detail_url)
        assert resp.status_code == 200
        assert resp.json()['text'] == 'Сколько будет 2+2?'

        by_text_url = reverse('question-by-text', kwargs={'query': '2+2'})
        resp = client.get(by_text_url)
        assert resp.status_code == 200
        assert any(x['id'] == q_id for x in resp.json())

        check_url = reverse('question-check', kwargs={'id': q_id})
        resp = _post_json(client, check_url, {'answer': ' 4 '})
        assert resp.status_code == 200
        assert resp.json()['is_correct'] is True

        resp = _post_json(client, check_url, {'answer': '5'})
        assert resp.status_code == 200
        assert resp.json()['is_correct'] is False

        resp = _put_json(
            client,
            detail_url,
            {
                'quiz': quiz.id,
                'category': category.id,
                'text': 'Сколько будет 3+3?',
                'description': 'Обновили',
                'options': ['5', '6', '7'],
                'correct_answer': '6',
                'explanation': '3+3=6',
                'difficulty': 'medium',
            },
        )
        assert resp.status_code == 200
        assert resp.json()['text'] == 'Сколько будет 3+3?'
        assert resp.json()['difficulty'] == 'medium'

        resp = client.delete(detail_url)
        assert resp.status_code == 204

        resp = client.get(detail_url)
        assert resp.status_code == 404

    def test_question_put_requires_quiz(self, client, question) -> None:
        """Проверяет, что PUT вопроса без обязательного поля quiz возвращает 400 с ошибкой по полю quiz."""

        detail_url = reverse('question-detail', kwargs={'id': question.id})
        resp = _put_json(
            client,
            detail_url,
            {
                'category': question.category_id,
                'text': 'Обновили',
                'description': '',
                'options': ['1', '2'],
                'correct_answer': '1',
                'explanation': '',
                'difficulty': 'easy',
            },
        )
        assert resp.status_code == 400
        assert 'quiz' in resp.json()

    def test_question_update_404(self, client, quiz, category) -> None:
        """Проверяет, что обновление несуществующего вопроса возвращает 404."""

        detail_url = reverse('question-detail', kwargs={'id': 999999})

        resp = _put_json(
            client,
            detail_url,
            {
                'quiz': quiz.id,
                'category': category.id,
                'text': 'Q',
                'description': '',
                'options': ['a', 'b'],
                'correct_answer': 'a',
                'explanation': '',
                'difficulty': 'easy',
            },
        )
        assert resp.status_code == 404

    def test_question_check_requires_string_answer(self, client, question) -> None:
        """Проверяет, что /check требует строковый answer: пустой payload и не-строка возвращают 400 с detail."""

        check_url = reverse('question-check', kwargs={'id': question.id})

        resp = _post_json(client, check_url, {})
        assert resp.status_code == 400
        assert 'detail' in resp.json()

        resp = _post_json(client, check_url, {'answer': 123})
        assert resp.status_code == 400
        assert resp.json()['detail'] == 'Поле "answer" должно быть строкой.'

    def test_question_validation_correct_answer_must_be_in_options(self, client, quiz, category) -> None:
        """Проверяет, что correct_answer должен входить в options (иначе 400 и ошибка по correct_answer)."""

        create_url = reverse('question-list-create')
        resp = _post_json(
            client,
            create_url,
            {
                'quiz': quiz.id,
                'category': category.id,
                'text': 'Q',
                'description': '',
                'options': ['a', 'b'],
                'correct_answer': 'c',
                'explanation': '',
                'difficulty': 'easy',
            },
        )
        assert resp.status_code == 400
        assert 'correct_answer' in resp.json()

    def test_question_validation_options_must_have_two_items(self, client, quiz, category) -> None:
        """Проверяет, что options должны содержать минимум два варианта (иначе 400 и ошибка по options)."""

        create_url = reverse('question-list-create')
        resp = _post_json(
            client,
            create_url,
            {
                'quiz': quiz.id,
                'category': category.id,
                'text': 'Q',
                'description': '',
                'options': ['a'],
                'correct_answer': 'a',
                'explanation': '',
                'difficulty': 'easy',
            },
        )
        assert resp.status_code == 400
        assert 'options' in resp.json()

    def test_question_validation_difficulty_choices(self, client, quiz, category) -> None:
        """Проверяет, что difficulty принимает только значения easy/medium/hard (иначе 400 и ошибка по difficulty)."""

        create_url = reverse('question-list-create')
        resp = _post_json(
            client,
            create_url,
            {
                'quiz': quiz.id,
                'category': category.id,
                'text': 'Q',
                'description': '',
                'options': ['a', 'b'],
                'correct_answer': 'a',
                'explanation': '',
                'difficulty': 'impossible',
            },
        )
        assert resp.status_code == 400
        assert 'difficulty' in resp.json()
