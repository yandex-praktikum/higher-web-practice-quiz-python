import pytest
from django.http import Http404

from quiz.models import Category
from quiz.services.category import CategoryService


@pytest.mark.django_db
class TestCategoryService:
    def setup_method(self) -> None:
        """Подготавливает сервис"""

        self.service = CategoryService()

    def test_create_and_get_category(self) -> None:
        """Тест создания и получения категории"""

        category = self.service.create_category('Science')
        fetched = self.service.get_category(category.id)
        assert fetched.title == 'Science'

    def test_update_category(self) -> None:
        """Тест обновления категории"""

        category = Category.objects.create(title='Old')
        updated = self.service.update_category(category.id, {'title': 'New'})
        assert updated.title == 'New'

    def test_delete_category(self) -> None:
        """Тест удаления категории"""

        category = Category.objects.create(title='Temp')
        self.service.delete_category(category.id)
        assert Category.objects.count() == 0

    def test_get_category_404(self) -> None:
        """Если категории нет - должен быть 404."""

        with pytest.raises(Http404):
            self.service.get_category(999999)

    def test_update_category_404(self) -> None:
        """Если категории нет - обновление должно дать 404."""

        with pytest.raises(Http404):
            self.service.update_category(999999, {'title': 'X'})

    def test_delete_category_404(self) -> None:
        """Если категории нет - удаление должно дать 404."""

        with pytest.raises(Http404):
            self.service.delete_category(999999)
