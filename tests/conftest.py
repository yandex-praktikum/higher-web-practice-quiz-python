import pytest

from quiz.models import Category, Question, Quiz


@pytest.fixture
def category(db) -> Category:
    """Категория для большинства тестов."""

    return Category.objects.create(title='Категория 1')


@pytest.fixture
def another_category(db) -> Category:
    """Вторая категория для тестов обновления/переназначения."""

    return Category.objects.create(title='Категория 2')


@pytest.fixture
def quiz(db) -> Quiz:
    """Квиз для большинства тестов."""

    return Quiz.objects.create(title='Квиз 1', description='Описание')


@pytest.fixture
def another_quiz(db) -> Quiz:
    """Второй квиз для тестов обновления/переназначения."""

    return Quiz.objects.create(title='Квиз 2', description='Другое описание')


@pytest.fixture
def question(db, quiz: Quiz, category: Category) -> Question:
    """Вопрос, привязанный к quiz и category."""

    return Question.objects.create(
        quiz=quiz,
        category=category,
        text='Сколько будет 2+2?',
        description='Тестовый вопрос',
        options=['3', '4', '5'],
        correct_answer='4',
        explanation='2+2=4',
        difficulty='easy',
    )
