from rest_framework.permissions import SAFE_METHODS, IsAuthenticatedOrReadOnly

from .models import Book


class IsOwnerOrReadOnly(IsAuthenticatedOrReadOnly):
    """Anyone can read a book, only its owner can change it or its chapters."""

    def has_object_permission(self, request, view, obj):
        book = obj if isinstance(obj, Book) else obj.book
        return request.method in SAFE_METHODS or book.owner_id == request.user.id
