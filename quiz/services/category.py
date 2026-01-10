"""Модуль с реализацией сервиса категорий."""

from __future__ import annotations

from typing import Any

from django.shortcuts import get_object_or_404

from quiz.dao import AbstractCategoryService
from quiz.models import Category


class CategoryService(AbstractCategoryService):
    """Сервис работы с категориями (CRUD)."""

    def list_categories(self) -> list[Category]:
        """Возвращает список всех категорий."""
        return list(Category.objects.all())

    def get_category(self, category_id: int) -> Category:
        """Возвращает категорию по ID."""
        return get_object_or_404(Category, id=category_id)

    def create_category(self, title: str) -> Category:
        """Создает категорию."""
        category = Category(title=title)
        category.full_clean()
        category.save()
        return category

    def update_category(self, category_id: int, data: dict[str, Any]) -> Category:
        """Обновляет категорию по ID."""
        category = self.get_category(category_id)

        if 'title' in data:
            category.title = data['title']

        category.full_clean()
        category.save()
        return category

    def delete_category(self, category_id: int) -> None:
        """Удаляет категорию по ID."""
        category = self.get_category(category_id)
        category.delete()
