import pytest
from django.http import Http404

from quiz.models import Question, Quiz
from quiz.services.quiz import QuizService


@pytest.mark.django_db
class TestQuizService:
    """Тесты сервиса QuizService (CRUD + поиск)."""

    def setup_method(self) -> None:
        """Создаёт экземпляр сервиса перед каждым тестом."""

        self.service = QuizService()

    def test_list_quizzes(self, quiz: Quiz) -> None:
        """Проверяет, что list_quizzes возвращает список, содержащий созданный квиз."""

        items = self.service.list_quizzes()
        assert any(x.id == quiz.id for x in items)

    def test_get_quiz(self, quiz: Quiz) -> None:
        """Проверяет, что get_quiz возвращает квиз по его идентификатору."""

        fetched = self.service.get_quiz(quiz.id)
        assert fetched.id == quiz.id

    def test_get_quiz_404(self) -> None:
        """Проверяет, что get_quiz для несуществующего квиза выбрасывает Http404."""

        with pytest.raises(Http404):
            self.service.get_quiz(999999)

    def test_create_quiz(self) -> None:
        """Проверяет создание квиза и сохранение его данных в базе."""

        created = self.service.create_quiz({'title': 'Новый квиз', 'description': 'Описание'})
        assert created.id is not None
        assert created.title == 'Новый квиз'
        assert created.description == 'Описание'

    def test_update_quiz(self, quiz: Quiz) -> None:
        """Проверяет обновление существующего квиза по его идентификатору."""

        updated = self.service.update_quiz(
            quiz.id,
            {'title': 'Обновлено', 'description': 'Новое'},
        )
        assert updated.title == 'Обновлено'
        assert updated.description == 'Новое'

    def test_get_quizes_by_title_case_insensitive(self) -> None:
        """Проверяет, что поиск по названию работает без учёта регистра."""

        self.service.create_quiz({'title': 'ТестКвизОбновлён', 'description': ''})
        found = self.service.get_quizes_by_title('квиз')
        assert any('квиз' in x.title.casefold() for x in found)

    def test_get_quizes_by_title_empty(self) -> None:
        """Проверяет, что поиск по отсутствующему названию возвращает пустой список."""

        found = self.service.get_quizes_by_title('не_существует')
        assert found == []

    def test_delete_quiz(self, quiz: Quiz) -> None:
        """Проверяет, что delete_quiz удаляет квиз из базы."""

        self.service.delete_quiz(quiz.id)
        assert Quiz.objects.filter(id=quiz.id).count() == 0

    def test_delete_quiz_cascade_questions(self, category, quiz) -> None:
        """Проверяет каскадное удаление вопросов при удалении квиза."""

        Question.objects.create(
            quiz=quiz,
            category=category,
            text='Q',
            description='',
            options=['a', 'b'],
            correct_answer='a',
            explanation='',
            difficulty='easy',
        )
        self.service.delete_quiz(quiz.id)
        assert Question.objects.filter(quiz_id=quiz.id).count() == 0
