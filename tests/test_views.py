import pytest
from django.urls import reverse


@pytest.mark.django_db
class TestCategoryAPI:
    def test_create_and_get_category(self, client) -> None:
        """Тест создания и получения категории"""

        create_url = reverse('category-list-create')
        response = client.post(
            create_url,
            {'title': 'History'},
            content_type='application/json',
        )
        assert response.status_code == 201
        created_id = response.json()['id']

        list_url = reverse('category-list-create')
        response = client.get(list_url)
        assert response.status_code == 200
        assert any(x['title'] == 'History' for x in response.json())

        detail_url = reverse('category-detail', kwargs={'id': created_id})
        response = client.get(detail_url)
        assert response.status_code == 200
        assert response.json()['title'] == 'History'
