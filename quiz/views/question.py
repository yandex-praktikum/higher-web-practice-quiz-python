"""Модуль с контроллерами для вопросов."""

from __future__ import annotations

from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from quiz.serializers import AnswerCheckSerializer, QuestionSerializer
from quiz.services.question import QuestionService


class QuestionListCreateView(APIView):
    """Список вопросов и создание нового вопроса."""

    def get(self, request: Request) -> Response:
        """Возвращает список всех вопросов."""
        questions = QuestionService().list_questions()
        return Response(QuestionSerializer(questions, many=True).data, status=status.HTTP_200_OK)

    def post(self, request: Request) -> Response:
        """Создаёт новый вопрос."""
        serializer = QuestionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = dict(serializer.validated_data)

        quiz = data.pop('quiz')
        category = data.pop('category')

        question = QuestionService().create_question(
            quiz_id=quiz.id,
            data={
                **data,
                'category_id': category.id,
            },
        )

        return Response(QuestionSerializer(question).data, status=status.HTTP_201_CREATED)


class QuestionDetailView(APIView):
    """Получение, обновление и удаление вопроса по идентификатору."""

    def get(self, request: Request, id: int) -> Response:
        """Возвращает вопрос по идентификатору."""
        question = QuestionService().get_question(id)
        return Response(QuestionSerializer(question).data, status=status.HTTP_200_OK)

    def put(self, request: Request, id: int) -> Response:
        """Обновляет вопрос по идентификатору."""
        serializer = QuestionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = dict(serializer.validated_data)

        quiz = data.pop('quiz', None)
        category = data.pop('category', None)

        if quiz is not None:
            data['quiz_id'] = quiz.id

        if category is not None:
            data['category_id'] = category.id

        question = QuestionService().update_question(question_id=id, data=data)
        return Response(QuestionSerializer(question).data, status=status.HTTP_200_OK)

    def delete(self, request: Request, id: int) -> Response:
        """Удаляет вопрос по идентификатору."""
        QuestionService().delete_question(id)
        return Response(status=status.HTTP_204_NO_CONTENT)


class QuestionByTextView(APIView):
    """Поиск вопросов по части текста."""

    def get(self, request: Request, query: str) -> Response:
        """Возвращает список вопросов, у которых текст содержит 'query'."""
        questions = QuestionService().get_questions_by_text(query)
        return Response(QuestionSerializer(questions, many=True).data, status=status.HTTP_200_OK)


class QuestionCheckAnswerView(APIView):
    """Проверка ответа на вопрос."""

    def post(self, request: Request, id: int) -> Response:
        """Проверяет поле 'answer' и возвращает результат проверки."""
        raw_answer = request.data.get('answer')

        if not isinstance(raw_answer, str):
            return Response(
                {'detail': 'Поле "answer" должно быть строкой.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = AnswerCheckSerializer(data={'answer': raw_answer})
        if not serializer.is_valid():
            return Response(
                {'detail': 'Поле "answer" должно быть строкой.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        answer: str = serializer.validated_data['answer']
        is_correct = QuestionService().check_answer(question_id=id, answer=answer)
        return Response({'is_correct': is_correct}, status=status.HTTP_200_OK)
