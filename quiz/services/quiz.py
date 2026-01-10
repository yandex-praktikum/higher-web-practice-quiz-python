"""Модуль с реализацией сервиса квизов."""

from __future__ import annotations

from typing import Any

from django.db import connection
from django.shortcuts import get_object_or_404

from quiz.dao import AbstractQuizService
from quiz.models import Quiz


class QuizService(AbstractQuizService):
    """Сервис работы с квизами (CRUD + поиск по названию)."""

    def list_quizzes(self) -> list[Quiz]:
        """Возвращает список всех квизов."""
        return list(Quiz.objects.all().order_by('id'))

    def get_quiz(self, quiz_id: int) -> Quiz:
        """
        Возвращает квиз по идентификатору.

        :param quiz_id: Идентификатор квиза.
        :return: Квиз из БД.
        """
        return get_object_or_404(Quiz, id=quiz_id)

    def get_quizes_by_title(self, title: str) -> list[Quiz]:
        """
        Возвращает список квизов по части названия (поиск без учёта регистра).

        :param title: Часть названия квиза.
        :return: Список квизов.
        """
        needle = title.strip()
        if not needle:
            return []

        quizzes_qs = Quiz.objects.all().order_by('id')

        if connection.vendor != 'sqlite':
            return list(quizzes_qs.filter(title__icontains=needle))

        needle_cf = needle.casefold()
        return [q for q in quizzes_qs if needle_cf in q.title.casefold()]

    def create_quiz(self, data: dict[str, Any]) -> Quiz:
        """
        Создаёт новый квиз.

        :param data: Данные из запроса для создания квиза.
        :return: Созданный квиз.
        """
        payload: dict[str, Any] = {}
        if 'title' in data:
            payload['title'] = data['title']
        if 'description' in data:
            payload['description'] = data['description']

        quiz = Quiz(**payload)
        quiz.full_clean()
        quiz.save()
        return quiz

    def update_quiz(self, quiz_id: int, data: dict[str, Any]) -> Quiz:
        """
        Обновляет существующий квиз.

        :param quiz_id: Идентификатор квиза.
        :param data: Данные для обновления квиза.
        :return: Обновлённый квиз.
        """
        quiz = self.get_quiz(quiz_id)

        if 'title' in data:
            quiz.title = data['title']
        if 'description' in data:
            quiz.description = data['description']

        quiz.full_clean()
        quiz.save()
        return quiz

    def delete_quiz(self, quiz_id: int) -> None:
        """
        Удаляет квиз по идентификатору.

        :param quiz_id: Идентификатор квиза.
        """
        quiz = self.get_quiz(quiz_id)
        quiz.delete()
