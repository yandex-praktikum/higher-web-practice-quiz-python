"""Модуль c моделями приложения quiz."""

from __future__ import annotations

from django.core.exceptions import ValidationError
from django.db import models


class Category(models.Model):
    """Категория вопросов для квизов."""

    title = models.CharField('Название', max_length=100, unique=True)

    class Meta:
        """Meta-настройки модели Category."""

        ordering = ('id',)
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'

    def __str__(self) -> str:
        """Возвращает строковое представление категории."""
        return self.title


class Quiz(models.Model):
    """Квиз - именованный набор вопросов."""

    title = models.CharField('Название', max_length=200, unique=True)
    description = models.CharField('Описание', max_length=500, blank=True)

    class Meta:
        """Meta-настройки модели Quiz."""

        ordering = ('id',)
        verbose_name = 'Квиз'
        verbose_name_plural = 'Квизы'

    def __str__(self) -> str:
        """Возвращает строковое представление квиза."""
        return self.title


class Difficulty(models.TextChoices):
    """Варианты сложностей для вопросов"""

    EASY = 'easy', 'Лёгкий'
    MEDIUM = 'medium', 'Средний'
    HARD = 'hard', 'Сложный'


class Question(models.Model):
    """Вопрос викторины."""

    quiz = models.ForeignKey(
        Quiz,
        on_delete=models.CASCADE,
        related_name='questions',
        verbose_name='Квиз',
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='questions',
        verbose_name='Категория',
    )

    text = models.CharField('Текст вопроса', max_length=500)
    description = models.CharField('Описание', max_length=500, blank=True)
    options = models.JSONField('Варианты ответа')
    correct_answer = models.CharField('Правильный ответ', max_length=500)
    explanation = models.CharField('Пояснение', max_length=250, blank=True)
    difficulty = models.CharField('Сложность', max_length=10, choices=Difficulty.choices)

    class Meta:
        """Meta-настройки модели Question."""

        ordering = ('id',)
        verbose_name = 'Вопрос'
        verbose_name_plural = 'Вопросы'

    def clean(self) -> None:
        """Минимальная модельная валидация данных вопроса."""
        if not isinstance(self.options, list) or len(self.options) < 2:
            raise ValidationError({'options': 'Options must be a list with at least two items.'})
        if self.correct_answer not in self.options:
            raise ValidationError({'correct_answer': 'Correct answer must be one of options.'})

    def __str__(self) -> str:
        """Возвращает строковое представление вопроса."""
        return self.text
