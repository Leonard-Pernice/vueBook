from django.urls import include, path
from rest_framework import routers

from . import views

router = routers.DefaultRouter()
router.register('books', views.BookViewSet)

urlpatterns = [
    path('auth/me/', views.CurrentUserView.as_view()),
    path('auth/login/', views.LoginView.as_view()),
    path('auth/signup/', views.SignUpView.as_view()),
    path('auth/logout/', views.LogoutView.as_view()),
    path('books/<int:book_id>/chapters/<int:number>/', views.ChapterView.as_view()),
    path('', include(router.urls)),
]
