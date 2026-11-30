
from django.urls import path
# from .views import CurrentUserView
# from .views import CurrentUserView, AdminTestView
from .views import (
    CurrentUserView,
    AdminTestView,
    UserListCreateView,
    UserDetailView,
)

urlpatterns = [
    path("me/", CurrentUserView.as_view(), name="current-user"),
    # path("api/auth/", include("warehouse.urls")),
      path("admin-test/", AdminTestView.as_view(), name="admin-test"),

       # User Management
    path("users/", UserListCreateView.as_view(), name="user-list-create"),
    path("users/<int:pk>/", UserDetailView.as_view(), name="user-detail"),
]
