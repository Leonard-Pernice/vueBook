from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from rest_framework import serializers

from .models import Book, Chapter, User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'email']


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(trim_whitespace=False)


class SignUpSerializer(LoginSerializer):
    def validate_email(self, email):
        if User.objects.filter(email__iexact=email).exists():
            raise serializers.ValidationError('There is already an account with this email address.')
        return email

    def validate(self, data):
        try:
            validate_password(data['password'], User(email=data['email']))
        except ValidationError as error:
            raise serializers.ValidationError({'password': error.messages})
        return data

    def create(self, data):
        return User.objects.create_user(**data)


class ChapterSerializer(serializers.ModelSerializer):
    class Meta:
        model = Chapter
        fields = ['number', 'title', 'image']
        read_only_fields = ['number']


class BookSerializer(serializers.ModelSerializer):
    chapters = ChapterSerializer(many=True, read_only=True)
    is_owner = serializers.SerializerMethodField()

    class Meta:
        model = Book
        fields = ['id', 'title', 'author', 'is_owner', 'chapters']

    def get_is_owner(self, book):
        return book.owner_id == self.context['request'].user.id


class EntryField(serializers.Field):
    """Plain text, or a pair of [options, text]."""
    default_error_messages = {'invalid': 'An entry must be text or a pair of [options, text].'}

    def to_internal_value(self, entry):
        is_pair = (
            isinstance(entry, list) and len(entry) == 2
            and isinstance(entry[0], dict) and isinstance(entry[1], str))
        if not is_pair and not isinstance(entry, str):
            self.fail('invalid')
        return entry


class ImportSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=255, required=False, allow_blank=True)
    player = serializers.CharField(max_length=255, required=False, allow_blank=True)
    content = serializers.ListField(child=EntryField(), max_length=20000, allow_empty=False)
