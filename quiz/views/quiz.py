"""Модуль с контроллерами для квизов."""

from __future__ import annotations

from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from quiz.serializers import QuestionSerializer, QuizSerializer
from quiz.services.question import QuestionService
from quiz.services.quiz import QuizService


class QuizListCreateView(APIView):
    """Список квизов и создание нового квиза."""

    def get(self, request: Request) -> Response:
        """Возвращает список всех квизов."""
        quizzes = QuizService().list_quizzes()
        return Response(QuizSerializer(quizzes, many=True).data, status=status.HTTP_200_OK)

    def post(self, request: Request) -> Response:
        """Создаёт новый квиз."""
        serializer = QuizSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        quiz = QuizService().create_quiz(serializer.validated_data)
        return Response(QuizSerializer(quiz).data, status=status.HTTP_201_CREATED)


class QuizDetailView(APIView):
    """Получение, обновление и удаление квиза по идентификатору."""

    def get(self, request: Request, id: int) -> Response:
        """Возвращает квиз по идентификатору."""
        quiz = QuizService().get_quiz(id)
        return Response(QuizSerializer(quiz).data, status=status.HTTP_200_OK)

    def put(self, request: Request, id: int) -> Response:
        """Обновляет квиз по идентификатору."""
        serializer = QuizSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        quiz = QuizService().update_quiz(id, serializer.validated_data)
        return Response(QuizSerializer(quiz).data, status=status.HTTP_200_OK)

    def delete(self, request: Request, id: int) -> Response:
        """Удаляет квиз по идентификатору."""
        QuizService().delete_quiz(id)
        return Response(status=status.HTTP_204_NO_CONTENT)


class QuizByTitleView(APIView):
    """Поиск квизов по части названия."""

    def get(self, request: Request, title: str) -> Response:
        """Возвращает список квизов, у которых название содержит 'title'."""
        quizzes = QuizService().get_quizes_by_title(title)
        return Response(QuizSerializer(quizzes, many=True).data, status=status.HTTP_200_OK)


class QuizRandomQuestionView(APIView):
    """Получение случайного вопроса из квиза."""

    def get(self, request: Request, id: int) -> Response:
        """Возвращает случайный вопрос для указанного квиза."""
        question = QuestionService().random_question_from_quiz(id)
        return Response(QuestionSerializer(question).data, status=status.HTTP_200_OK)
