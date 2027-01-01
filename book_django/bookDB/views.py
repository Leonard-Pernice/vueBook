from django.contrib.auth import authenticate, login, logout
from django.db.models import Prefetch
from django.shortcuts import get_object_or_404
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from rest_framework import status, viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .importer import ImportProblem, delete_chapter, import_chapter
from .models import Book, Chapter
from .permissions import IsOwnerOrReadOnly
from .serializers import (
    BookSerializer, ChapterSerializer, ImportSerializer, LoginSerializer, SignUpSerializer, UserSerializer,
)
from .story import chapter_contents


@method_decorator(ensure_csrf_cookie, name='dispatch')
class CurrentUserView(APIView):
    """Who is logged in. Also hands out the CSRF cookie that every other request needs."""
    permission_classes = [AllowAny]

    def get(self, request):
        user = UserSerializer(request.user).data if request.user.is_authenticated else None
        return Response({'user': user})


@method_decorator(csrf_protect, name='dispatch')
class LoginView(APIView):
    permission_classes = [AllowAny]
    throttle_scope = 'auth'

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = authenticate(request, **serializer.validated_data)
        if user is None:
            raise ValidationError('The email address or password is wrong.')
        login(request, user)
        return Response(UserSerializer(user).data)


@method_decorator(csrf_protect, name='dispatch')
class SignUpView(APIView):
    permission_classes = [AllowAny]
    throttle_scope = 'auth'

    def post(self, request):
        serializer = SignUpSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        login(request, user)
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)


@method_decorator(csrf_protect, name='dispatch')
class LogoutView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        logout(request)
        return Response(status=status.HTTP_204_NO_CONTENT)


class BookViewSet(viewsets.ModelViewSet):
    serializer_class = BookSerializer
    permission_classes = [IsOwnerOrReadOnly]
    queryset = Book.objects.prefetch_related(Prefetch('chapters', Chapter.objects.defer('source')))

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class ChapterView(APIView):
    permission_classes = [IsOwnerOrReadOnly]

    def get_chapter(self, book_id, number):
        chapters = Chapter.objects.select_related('book').defer('source')
        chapter = get_object_or_404(chapters, book=book_id, number=number)
        self.check_object_permissions(self.request, chapter)
        return chapter

    def details(self, chapter):
        return ChapterSerializer(chapter, context={'request': self.request}).data

    def get(self, request, book_id, number):
        chapter = self.get_chapter(book_id, number)
        return Response({**self.details(chapter), **chapter_contents(chapter)})

    def put(self, request, book_id, number):
        """
        Import a chapter, replacing it if it exists. Either all of it is stored or nothing.
        With the header "If-None-Match: *" an existing chapter is left alone.
        """
        book = get_object_or_404(Book, pk=book_id)
        self.check_object_permissions(request, book)
        if request.headers.get('If-None-Match') == '*' and book.chapters.filter(number=number).exists():
            raise ValidationError(f'Chapter {number} already exists in this book.')
        serializer = ImportSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        source = dict(serializer.validated_data)
        title = source.pop('title', None)
        try:
            chapter = import_chapter(book, number, source, title)
        except ImportProblem as problem:
            raise ValidationError(str(problem))
        return Response({**self.details(chapter), 'paragraphs': chapter.paragraphs.count()})

    def patch(self, request, book_id, number):
        chapter = self.get_chapter(book_id, number)
        serializer = ChapterSerializer(chapter, data=request.data, partial=True, context={'request': request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def delete(self, request, book_id, number):
        try:
            delete_chapter(self.get_chapter(book_id, number))
        except ImportProblem as problem:
            raise ValidationError(f'Later chapters depend on this one. {problem}')
        return Response(status=status.HTTP_204_NO_CONTENT)
