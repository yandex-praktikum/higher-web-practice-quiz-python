"""Модуль с контроллерами для категорий."""

from __future__ import annotations

from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from quiz.serializers import CategorySerializer
from quiz.services.category import CategoryService


class CategoryListCreateView(APIView):
    """Работа с категориями: список (GET) и создание (POST)."""

    def get(self, request: Request) -> Response:
        """Возвращает список всех категорий."""
        service = CategoryService()
        categories = service.list_categories()
        return Response(CategorySerializer(categories, many=True).data, status=status.HTTP_200_OK)

    def post(self, request: Request) -> Response:
        """Создаёт новую категорию."""
        serializer = CategorySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        service = CategoryService()
        category = service.create_category(serializer.validated_data['title'])
        return Response(CategorySerializer(category).data, status=status.HTTP_201_CREATED)


class CategoryDetailView(APIView):
    """Работа с одной категорией по id: получить/обновить/удалить."""

    def get(self, request: Request, id: int) -> Response:
        """Возвращает категорию по id."""
        service = CategoryService()
        category = service.get_category(id)
        return Response(CategorySerializer(category).data, status=status.HTTP_200_OK)

    def put(self, request: Request, id: int) -> Response:
        """Полностью обновляет категорию по id."""
        serializer = CategorySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        service = CategoryService()
        category = service.update_category(id, serializer.validated_data)
        return Response(CategorySerializer(category).data, status=status.HTTP_200_OK)

    def delete(self, request: Request, id: int) -> Response:
        """Удаляет категорию по id."""
        service = CategoryService()
        service.delete_category(id)
        return Response(status=status.HTTP_204_NO_CONTENT)
