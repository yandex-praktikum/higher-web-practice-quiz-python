"""Модуль с сериализаторами приложения quiz."""

from __future__ import annotations

from typing import Any

from rest_framework import serializers

from quiz.models import Category, Difficulty, Question, Quiz


class CategorySerializer(serializers.ModelSerializer):
    """Сериализатор для категорий."""

    class Meta:
        """Meta-настройки сериализатора CategorySerializer."""

        model = Category
        fields = ('id', 'title')

    def validate_title(self, value: str) -> str:
        """Нормализует title: trim + запрет пустых строк + ограничение длины."""
        title = value.strip()
        if not title:
            raise serializers.ValidationError('Title must not be empty.')
        if len(title) > 100:
            raise serializers.ValidationError('Title must be at most 100 characters.')
        return title


class QuestionSerializer(serializers.ModelSerializer):
    """Сериализатор для вопросов."""

    class Meta:
        """Meta-настройки сериализатора QuestionSerializer."""

        model = Question
        fields = (
            'id',
            'quiz',
            'category',
            'text',
            'description',
            'options',
            'correct_answer',
            'explanation',
            'difficulty',
        )

    def validate_text(self, value: str) -> str:
        """Нормализует text: trim + запрет пустых строк + ограничение длины."""
        text = value.strip()
        if not text:
            raise serializers.ValidationError('Text must not be empty.')
        if len(text) > 500:
            raise serializers.ValidationError('Text must be at most 500 characters.')
        return text

    def validate_description(self, value: str) -> str:
        """Нормализует description: trim + ограничение длины."""
        desc = value.strip()
        if len(desc) > 500:
            raise serializers.ValidationError('Description must be at most 500 characters.')
        return desc

    def validate_explanation(self, value: str) -> str:
        """Нормализует explanation: trim + ограничение длины."""
        expl = value.strip()
        if len(expl) > 250:
            raise serializers.ValidationError('Explanation must be at most 250 characters.')
        return expl

    def validate_correct_answer(self, value: str) -> str:
        """Нормализует correct_answer: trim + запрет пустых строк + ограничение длины."""
        ans = value.strip()
        if not ans:
            raise serializers.ValidationError('Correct answer must not be empty.')
        if len(ans) > 500:
            raise serializers.ValidationError('Correct answer must be at most 500 characters.')
        return ans

    def validate_options(self, value: Any) -> list[str]:
        """Проверяет options: список строк, минимум 2, без пустых значений и дублей после trim."""
        if not isinstance(value, list):
            raise serializers.ValidationError('Options must be a list.')
        if len(value) < 2:
            raise serializers.ValidationError('Options must contain at least two items.')

        normalized: list[str] = []
        for item in value:
            if not isinstance(item, str):
                raise serializers.ValidationError('Each option must be a string.')
            item_norm = item.strip()
            if not item_norm:
                raise serializers.ValidationError('Each option must be a non-empty string.')
            normalized.append(item_norm)

        uniq = list(dict.fromkeys(normalized))
        if len(uniq) < 2:
            raise serializers.ValidationError('Options must contain at least two distinct items.')

        return uniq

    def validate_difficulty(self, value: str) -> str:
        """Проверяет difficulty: значение должно быть одним из easy/medium/hard."""
        allowed = {Difficulty.EASY, Difficulty.MEDIUM, Difficulty.HARD}
        if value not in allowed:
            raise serializers.ValidationError('Difficulty must be one of: easy, medium, hard.')
        return value

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        """Проверяет, что correct_answer входит в options (после нормализации)."""
        options = attrs.get('options')
        correct = attrs.get('correct_answer')

        if self.instance is not None:
            if options is None:
                options = self.instance.options
            if correct is None:
                correct = self.instance.correct_answer

        if isinstance(options, list) and isinstance(correct, str):
            correct_norm = correct.strip()
            options_norm = [str(o).strip() for o in options]
            if correct_norm not in options_norm:
                raise serializers.ValidationError({'correct_answer': 'Correct answer must be one of options.'})
            attrs['correct_answer'] = correct_norm

        return attrs


class QuizSerializer(serializers.ModelSerializer):
    """Сериализатор для квизов."""

    class Meta:
        """Meta-настройки сериализатора QuizSerializer."""

        model = Quiz
        fields = ('id', 'title', 'description')

    def validate_title(self, value: str) -> str:
        """Нормализует title: trim + запрет пустых строк + ограничение длины."""
        title = value.strip()
        if not title:
            raise serializers.ValidationError('Title must not be empty.')
        if len(title) > 200:
            raise serializers.ValidationError('Title must be at most 200 characters.')
        return title

    def validate_description(self, value: str) -> str:
        """Нормализует description: trim + ограничение длины."""
        desc = value.strip()
        if len(desc) > 500:
            raise serializers.ValidationError('Description must be at most 500 characters.')
        return desc


class AnswerCheckSerializer(serializers.Serializer):
    """Сериализатор для проверки ответа на вопрос (POST /api/question/<id>/check)."""

    answer = serializers.CharField()

    def validate_answer(self, value: str) -> str:
        """Нормализует answer: trim + запрет пустых строк."""
        ans = value.strip()
        if not ans:
            raise serializers.ValidationError('Answer must not be empty.')
        return ans
