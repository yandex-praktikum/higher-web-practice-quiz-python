"""Админка приложения quiz."""

from __future__ import annotations

from django.contrib import admin

from quiz.models import Category, Question, Quiz


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """Настройки админки для Category."""

    list_display = ('id', 'title')
    search_fields = ('title',)
    ordering = ('id',)


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    """Настройки админки для Quiz."""

    list_display = ('id', 'title', 'description')
    search_fields = ('title', 'description')
    ordering = ('id',)


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    """Настройки админки для Question."""

    list_display = (
        'id',
        'quiz',
        'category',
        'difficulty',
        'text',
        'correct_answer',
    )
    search_fields = (
        'text',
        'description',
        'correct_answer',
        'explanation',
        'quiz__title',
        'category__title',
    )
    list_filter = (
        'difficulty',
        'quiz',
        'category',
    )
    ordering = ('id',)
    list_select_related = ('quiz', 'category')
    autocomplete_fields = ('quiz', 'category')
