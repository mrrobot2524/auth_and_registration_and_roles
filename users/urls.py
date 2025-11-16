from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    RegisterView,
    LoginView,
    ProfileView,
    UpdateProfileView,
    LogoutView,
    DeactivateUserView,
    AccessRuleViewSet,
)

app_name = "users"

# Роутер для админских правил доступа
router = DefaultRouter()
router.register(r'access-rules', AccessRuleViewSet, basename='access-rules')

urlpatterns = [
    path("register/", RegisterView.as_view(), name="register"),
    path("login/", LoginView.as_view(), name="login"),
    path("profile/", ProfileView.as_view(), name="profile"),
    path("profile/update/", UpdateProfileView.as_view(), name="update-profile"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("deactivate/", DeactivateUserView.as_view(), name="deactivate-account"),
    
    # Включаем роутер админских правил
    path("api/v1/", include(router.urls)),
]
