import random
import string

from django.db import transaction
from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.exceptions import ValidationError
from rest_framework.generics import CreateAPIView
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import ConfirmationCode, CustomUser
from .serializers import (
    AuthValidateSerializer,
    ConfirmationSerializer,
    ConfirmSerializer,
    RegisterSerializer,
    RegisterValidateSerializer,
)


class AuthorizationAPIView(APIView):
    @swagger_auto_schema(
        request_body=AuthValidateSerializer,
        responses={
            200: openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    "key": openapi.Schema(type=openapi.TYPE_STRING),
                },
            ),
            400: openapi.Response(description="Ошибка валидации или учётных данных"),
        },
    )
    def post(self, request):
        serializer = AuthValidateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data["email"]
        password = serializer.validated_data["password"]

        try:
            user = CustomUser.objects.get(email=email)
        except CustomUser.DoesNotExist:
            user = None

        if user is None or not user.check_password(password):
            raise ValidationError("Неверный email или пароль.")

        if not user.is_active:
            raise ValidationError("У вас нет доступа.")

        token, _ = Token.objects.get_or_create(user=user)
        return Response(data={"key": token.key})


class RegistrationAPIView(CreateAPIView):
    serializer_class = RegisterValidateSerializer

    @swagger_auto_schema(
        responses={
            201: RegisterSerializer,
            400: "Ошибка валидации",
        },
    )
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data["email"]
        password = serializer.validated_data["password"]

        # Use transaction to ensure data consistency
        with transaction.atomic():
            user = CustomUser.objects.create_user(
                email=email,
                password=password,
                is_active=False,
                birthdate=serializer.validated_data.get("birthdate"),
            )

            # Create a random 6-digit code
            code = "".join(random.choices(string.digits, k=6))

            confirmation_code = ConfirmationCode.objects.create(user=user, code=code)

        return Response(
            RegisterSerializer({"user_id": user.id, "code": code}).data,
            status=status.HTTP_201_CREATED,
        )


class ConfirmUserAPIView(CreateAPIView):
    serializer_class = ConfirmationSerializer
    @swagger_auto_schema(responses={
        200: ConfirmSerializer,
        400: "Ошибка валидации"
    })
    def post(self, request):
        serializer = ConfirmationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user_id = serializer.validated_data["user_id"]

        with transaction.atomic():
            user = CustomUser.objects.get(id=user_id)
            user.is_active = True
            user.save()

            token, _ = Token.objects.get_or_create(user=user)

            ConfirmationCode.objects.filter(user=user).delete()

        return Response(
            ConfirmSerializer({"message": "User аккаунт активирован", "key": token.key}).data,
            status=status.HTTP_200_OK

        )
