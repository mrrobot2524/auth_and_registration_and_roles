from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions, viewsets
from rest_framework_simplejwt.tokens import RefreshToken
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from .serializers import RegisterSerializer
from .permissions import CustomAccessPermission

from .models import CustomUser, AccessRule
from .serializers import RegisterSerializer, LoginSerializer, UserUpdateSerializer, DeleteUserSerializer, AccessRuleSerializer

# Регистрация
class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]

    @swagger_auto_schema(request_body=RegisterSerializer)
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()

            # создаём JWT токены
            refresh = RefreshToken.for_user(user)

            return Response({
                "user": RegisterSerializer(user).data,
                "refresh": str(refresh),
                "access": str(refresh.access_token)
            }, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)



# Логин
class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    @swagger_auto_schema(request_body=LoginSerializer)
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data["user"]
            refresh = RefreshToken.for_user(user)

            return Response({
                "user": RegisterSerializer(user).data,
                "refresh": str(refresh),
                "access": str(refresh.access_token)
            }, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# Профиль (текущий пользователь)
class ProfileView(APIView):
    resource_name = 'profile'  
    permission_classes = [permissions.IsAuthenticated, CustomAccessPermission]

    @swagger_auto_schema(
        responses={200: RegisterSerializer}
    )
    def get(self, request):
        """
        Получение данных текущего пользователя.
        Если пользователь не авторизован -> 401
        Если пользователь не имеет доступа по правилам -> 403
        """
        serializer = RegisterSerializer(request.user)
        return Response(serializer.data, status=status.HTTP_200_OK)



# Обновление профиля
class UpdateProfileView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @swagger_auto_schema(request_body=UserUpdateSerializer, responses={200: RegisterSerializer})
    def put(self, request):
        serializer = UserUpdateSerializer(
            request.user,
            data=request.data,
            partial=True
        )
        if serializer.is_valid():
            user = serializer.save()
            return Response(RegisterSerializer(user).data)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)



# Логаут (JWT)
class LogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @swagger_auto_schema(
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'refresh': openapi.Schema(type=openapi.TYPE_STRING, description='Refresh token')
            },
            required=['refresh']
        ),
        responses={205: 'Logged out successfully'}
    )
    def post(self, request):
        try:
            refresh_token = request.data["refresh"]
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response({"detail": "Вы успешно вышли"}, status=status.HTTP_205_RESET_CONTENT)

        except Exception:
            return Response({"detail": "Ошибка при выходе"}, status=status.HTTP_400_BAD_REQUEST)



# Деактивизация профиля
class DeactivateUserView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @swagger_auto_schema(
        request_body=DeleteUserSerializer,
        responses={200: "User deactivated successfully"}
    )
    def delete(self, request):
        serializer = DeleteUserSerializer(data=request.data)
        if serializer.is_valid():
            if serializer.validated_data.get("confirm"):
                user = request.user
                user.is_active = False  # деактивация
                user.save()
                return Response({"detail": "Аккаунт деактивирован"}, status=status.HTTP_200_OK)
            else:
                return Response({"detail": "Удаление не подтверждено"}, status=status.HTTP_400_BAD_REQUEST)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    

class IsAdminUser(permissions.BasePermission):
    """
    Разрешить доступ только администратору.
    """
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_staff)

class AccessRuleViewSet(viewsets.ModelViewSet):
    queryset = AccessRule.objects.all()
    serializer_class = AccessRuleSerializer
    permission_classes = [permissions.IsAdminUser]