import pytest
from django.core.exceptions import ValidationError
from django.http import Http404

from quiz.models import Category, Question, Quiz
from quiz.services.question import QuestionService


@pytest.mark.django_db
class TestQuestionService:
    """Тесты сервиса QuestionService (CRUD + спец-методы)."""

    def setup_method(self) -> None:
        """Создаёт экземпляр сервиса перед каждым тестом."""

        self.service = QuestionService()

    def test_list_questions(self, question: Question) -> None:
        """Проверяет, что list_questions возвращает список, содержащий созданный вопрос."""

        items = self.service.list_questions()
        assert any(x.id == question.id for x in items)

    def test_get_question(self, question: Question) -> None:
        """Проверяет, что get_question возвращает вопрос по его идентификатору."""

        fetched = self.service.get_question(question.id)
        assert fetched.id == question.id

    def test_get_question_404(self) -> None:
        """Проверяет, что get_question для несуществующего вопроса выбрасывает Http404."""

        with pytest.raises(Http404):
            self.service.get_question(999999)

    def test_get_questions_by_text(self, question: Question) -> None:
        """Проверяет, что поиск по тексту находит вопрос по подстроке."""

        found = self.service.get_questions_by_text('2+2')
        assert any(x.id == question.id for x in found)

    def test_get_questions_for_quiz(self, question: Question) -> None:
        """Проверяет, что get_questions_for_quiz возвращает вопросы, относящиеся к указанному квизу."""

        found = self.service.get_questions_for_quiz(question.quiz_id)
        assert any(x.id == question.id for x in found)

    def test_create_question(self, quiz: Quiz, category: Category) -> None:
        """Проверяет создание вопроса и корректное заполнение связей quiz/category."""

        created = self.service.create_question(
            quiz_id=quiz.id,
            data={
                'category_id': category.id,
                'text': 'Сколько будет 3+3?',
                'description': '',
                'options': ['5', '6', '7'],
                'correct_answer': '6',
                'explanation': '',
                'difficulty': 'medium',
            },
        )
        assert created.id is not None
        assert created.quiz_id == quiz.id
        assert created.category_id == category.id

    def test_create_question_invalid_options(self, quiz: Quiz, category: Category) -> None:
        """Проверяет, что создание вопроса с options < 2 приводит к ValidationError."""

        with pytest.raises(ValidationError):
            self.service.create_question(
                quiz_id=quiz.id,
                data={
                    'category_id': category.id,
                    'text': 'Q',
                    'description': '',
                    'options': ['only_one'],
                    'correct_answer': 'only_one',
                    'explanation': '',
                    'difficulty': 'easy',
                },
            )

    def test_create_question_invalid_correct_answer(self, quiz: Quiz, category: Category) -> None:
        """Проверяет, что correct_answer вне options приводит к ValidationError."""

        with pytest.raises(ValidationError):
            self.service.create_question(
                quiz_id=quiz.id,
                data={
                    'category_id': category.id,
                    'text': 'Q',
                    'description': '',
                    'options': ['a', 'b'],
                    'correct_answer': 'c',
                    'explanation': '',
                    'difficulty': 'easy',
                },
            )

    def test_update_question(self, question: Question, another_category: Category) -> None:
        """Проверяет обновление полей вопроса и смену категории по category_id."""

        updated = self.service.update_question(
            question_id=question.id,
            data={
                'category_id': another_category.id,
                'text': 'Обновили текст',
                'options': ['1', '2'],
                'correct_answer': '1',
                'difficulty': 'hard',
            },
        )
        assert updated.text == 'Обновили текст'
        assert updated.category_id == another_category.id
        assert updated.correct_answer == '1'
        assert updated.difficulty == 'hard'

    def test_update_question_invalid(self, question: Question) -> None:
        """Проверяет, что некорректное обновление (correct_answer вне options) приводит к ValidationError."""

        with pytest.raises(ValidationError):
            self.service.update_question(
                question_id=question.id,
                data={
                    'options': ['a', 'b'],
                    'correct_answer': 'c',
                },
            )

    def test_delete_question(self, question: Question) -> None:
        """Проверяет, что delete_question удаляет вопрос из базы."""

        self.service.delete_question(question.id)
        assert Question.objects.filter(id=question.id).count() == 0

    def test_check_answer_ignores_spaces_and_case(self, question: Question) -> None:
        """Проверяет, что check_answer игнорирует пробелы по краям и регистр."""

        assert self.service.check_answer(question.id, ' 4 ') is True
        assert self.service.check_answer(question.id, 'FOUR') is False

    def test_random_question_from_quiz(self, question: Question) -> None:
        """Проверяет, что random_question_from_quiz возвращает вопрос из указанного квиза."""

        got = self.service.random_question_from_quiz(question.quiz_id)
        assert got.quiz_id == question.quiz_id

    def test_random_question_from_quiz_404_if_empty(self, quiz: Quiz) -> None:
        """Проверяет, что random_question_from_quiz для квиза без вопросов выбрасывает Http404."""

        with pytest.raises(Http404):
            self.service.random_question_from_quiz(quiz.id)
