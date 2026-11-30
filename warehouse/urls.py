
from django.urls import path
# from .views import CurrentUserView
# from .views import CurrentUserView, AdminTestView
from .views import (
    CurrentUserView,
    AdminTestView,
    UserListCreateView,
    UserDetailView,
    PalletListCreateView,
    PalletUnloadView,
    WarehouseLocationListView,
    ShuttleStatusView,
    AuditorDashboardView,
)

urlpatterns = [
    path("me/", CurrentUserView.as_view(), name="current-user"),
    # path("api/auth/", include("warehouse.urls")),
      path("admin-test/", AdminTestView.as_view(), name="admin-test"),

       # User Management
    path("users/", UserListCreateView.as_view(), name="user-list-create"),
    path("users/<int:pk>/", UserDetailView.as_view(), name="user-detail"),

    path("warehouse/pallets/", PalletListCreateView.as_view(), name="pallet-list-create"),

    path(
    "warehouse/pallets/<int:pk>/unload/",
    PalletUnloadView.as_view(),
    name="pallet-unload",
    ),
    path(
    "warehouse/locations/",
    WarehouseLocationListView.as_view(),
    name="warehouse-location-list",
    ),
    path(
    "warehouse/shuttle/",
    ShuttleStatusView.as_view(),
    name="shuttle-status",
    ),
    path(
    "warehouse/dashboard/",
    AuditorDashboardView.as_view(),
    name="auditor-dashboard"
    ),
]
