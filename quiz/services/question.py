"""Модуль с реализацией сервиса вопросов."""

from __future__ import annotations

import random
from typing import Any

from django.http import Http404
from django.shortcuts import get_object_or_404

from quiz.dao import AbstractQuestionService
from quiz.models import Category, Question, Quiz


class QuestionService(AbstractQuestionService):
    """Сервис работы с вопросами (CRUD + спец-методы)."""

    def list_questions(self) -> list[Question]:
        """
        Возвращает список всех вопросов.

        :return: Список вопросов.
        """
        return list(Question.objects.select_related('quiz', 'category').order_by('id'))

    def get_question(self, question_id: int) -> Question:
        """
        Возвращает вопрос по идентификатору.

        :param question_id: Идентификатор вопроса.
        :return: Вопрос из БД.
        """
        return get_object_or_404(
            Question.objects.select_related('quiz', 'category'),
            id=question_id,
        )

    def get_questions_by_text(self, text: str) -> list[Question]:
        """
        Возвращает список вопросов по части текста (поиск без учёта регистра).

        :param text: Часть текста вопроса.
        :return: Список вопросов.
        """
        return list(Question.objects.select_related('quiz', 'category').filter(text__icontains=text).order_by('id'))

    def get_questions_for_quiz(self, quiz_id: int) -> list[Question]:
        """
        Возвращает список вопросов для конкретного квиза.

        :param quiz_id: Идентификатор квиза.
        :return: Список вопросов квиза.
        """
        return list(Question.objects.select_related('quiz', 'category').filter(quiz_id=quiz_id).order_by('id'))

    def create_question(self, quiz_id: int, data: dict[str, Any]) -> Question:
        """
        Создаёт новый вопрос.

        :param quiz_id: Идентификатор квиза, к которому относится вопрос.
        :param data: Данные из запроса для создания вопроса.
        :return: Созданный вопрос.
        """
        quiz = get_object_or_404(Quiz, id=quiz_id)

        category_ref = data.get('category_id', data.get('category'))
        if isinstance(category_ref, Category):
            category_id = category_ref.id
        else:
            category_id = category_ref
        category = get_object_or_404(Category, id=category_id)

        payload: dict[str, Any] = {
            'quiz': quiz,
            'category': category,
        }

        for key in (
            'text',
            'description',
            'options',
            'correct_answer',
            'explanation',
            'difficulty',
        ):
            if key in data:
                payload[key] = data[key]

        question = Question(**payload)
        question.full_clean()
        question.save()
        return question

    def update_question(self, question_id: int, data: dict[str, Any]) -> Question:
        """
        Обновляет существующий вопрос.

        :param question_id: Идентификатор вопроса.
        :param data: Данные для обновления вопроса.
        :return: Обновлённый вопрос.
        """
        question = self.get_question(question_id)

        quiz_ref = data.get('quiz_id', data.get('quiz'))
        if quiz_ref is not None:
            if isinstance(quiz_ref, Quiz):
                quiz_id = quiz_ref.id
            else:
                quiz_id = quiz_ref
            question.quiz = get_object_or_404(Quiz, id=quiz_id)

        category_ref = data.get('category_id', data.get('category'))
        if category_ref is not None:
            if isinstance(category_ref, Category):
                category_id = category_ref.id
            else:
                category_id = category_ref
            question.category = get_object_or_404(Category, id=category_id)

        for key in (
            'text',
            'description',
            'options',
            'correct_answer',
            'explanation',
            'difficulty',
        ):
            if key in data:
                setattr(question, key, data[key])

        question.full_clean()
        question.save()
        return question

    def delete_question(self, question_id: int) -> None:
        """
        Удаляет вопрос по идентификатору.

        :param question_id: Идентификатор вопроса.
        """
        question = self.get_question(question_id)
        question.delete()

    def check_answer(self, question_id: int, answer: str) -> bool:
        """
        Проверяет ответ на вопрос (сравнение без учёта регистра и пробелов по краям).

        :param question_id: Идентификатор вопроса.
        :param answer: Ответ пользователя.
        :return: True, если ответ правильный, иначе False.
        """
        question = self.get_question(question_id)

        expected = str(question.correct_answer).strip().casefold()
        given = str(answer).strip().casefold()

        return given == expected

    def random_question_from_quiz(self, quiz_id: int) -> Question:
        """
        Возвращает случайный вопрос из указанного квиза.

        :param quiz_id: Идентификатор квиза.
        :return: Случайный вопрос.
        """
        qs = Question.objects.select_related('quiz', 'category').filter(quiz_id=quiz_id)
        count = qs.count()
        if count == 0:
            raise Http404('No Question matches the given query.')

        index = random.randint(0, count - 1)
        return qs[index]
