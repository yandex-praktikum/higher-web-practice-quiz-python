import json

import pytest
from django.urls import reverse

from quiz.models import Category, Question


def _post_json(client, url: str, payload: dict) -> object:
    """Отправляет POST-запрос с JSON-телом."""

    return client.post(url, data=json.dumps(payload), content_type='application/json')


def _put_json(client, url: str, payload: dict) -> object:
    """Отправляет PUT-запрос с JSON-телом."""

    return client.put(url, data=json.dumps(payload), content_type='application/json')


@pytest.mark.django_db
class TestCategoryAPIExtra:
    def test_category_update_and_delete(self, client) -> None:
        """Проверяет обновление категории через PUT и последующее удаление через DELETE."""

        create_url = reverse('category-list-create')
        resp = _post_json(client, create_url, {'title': 'История'})
        assert resp.status_code == 201
        cat_id = resp.json()['id']

        detail_url = reverse('category-detail', kwargs={'id': cat_id})
        resp = _put_json(client, detail_url, {'title': 'История Древняя'})
        assert resp.status_code == 200
        assert resp.json()['title'] == 'История Древняя'

        resp = client.delete(detail_url)
        assert resp.status_code == 204

        resp = client.get(detail_url)
        assert resp.status_code == 404

    def test_category_update_404(self, client) -> None:
        """Проверяет, что обновление несуществующей категории возвращает 404."""

        url = reverse('category-detail', kwargs={'id': 999999})
        resp = _put_json(client, url, {'title': 'X'})
        assert resp.status_code == 404

    def test_category_delete_404(self, client) -> None:
        """Проверяет, что удаление несуществующей категории возвращает 404."""

        url = reverse('category-detail', kwargs={'id': 999999})
        resp = client.delete(url)
        assert resp.status_code == 404

    def test_category_unique_validation(self, client) -> None:
        """Проверяет, что создание категории с дублирующим title возвращает 400 и ошибку по полю title."""

        create_url = reverse('category-list-create')
        resp = _post_json(client, create_url, {'title': 'Уникальная'})
        assert resp.status_code == 201

        resp = _post_json(client, create_url, {'title': 'Уникальная'})
        assert resp.status_code == 400
        assert 'title' in resp.json()
