
from django.contrib.auth import authenticate
from rest_framework import serializers

from .models import ConfirmationPurpose, ConfirmationToken, User, UserType


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'email', 'first_name', 'last_name', 'company', 'position', 'type', 'email_confirmed', 'is_staff', 'is_superuser')
        read_only_fields = ('id', 'email_confirmed', 'type', 'is_staff', 'is_superuser')


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    password2 = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ('email', 'password', 'password2', 'first_name', 'last_name', 'company', 'position')

    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({'password2': 'Пароли не совпадают.'})
        return attrs

    def create(self, validated_data):
        validated_data.pop('password2')
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.type = UserType.BUYER
        user.set_password(password)
        user.save()
        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        user = authenticate(email=attrs['email'], password=attrs['password'])
        if not user:
            raise serializers.ValidationError('Неверный email или пароль.')
        if not user.email_confirmed:
            raise serializers.ValidationError('Email не подтверждён.')
        attrs['user'] = user
        return attrs


class ConfirmEmailSerializer(serializers.Serializer):
    email = serializers.EmailField()
    token = serializers.UUIDField()

    def validate(self, attrs):
        try:
            token_obj = ConfirmationToken.objects.select_related('user').get(
                user__email=attrs['email'],
                token=attrs['token'],
                purpose=ConfirmationPurpose.REGISTRATION,
                is_used=False,
            )
        except ConfirmationToken.DoesNotExist as exc:
            raise serializers.ValidationError('Токен подтверждения не найден.') from exc

        if token_obj.is_expired:
            raise serializers.ValidationError('Токен подтверждения истёк.')

        attrs['token_obj'] = token_obj
        return attrs


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def validate_email(self, value):
        if not User.objects.filter(email=value).exists():
            raise serializers.ValidationError('Пользователь с таким email не найден.')
        return value


class PasswordResetConfirmSerializer(serializers.Serializer):
    email = serializers.EmailField()
    token = serializers.UUIDField()
    new_password = serializers.CharField(write_only=True, min_length=8)

    def validate(self, attrs):
        try:
            token_obj = ConfirmationToken.objects.select_related('user').get(
                user__email=attrs['email'],
                token=attrs['token'],
                purpose=ConfirmationPurpose.PASSWORD_RESET,
                is_used=False,
            )
        except ConfirmationToken.DoesNotExist as exc:
            raise serializers.ValidationError('Токен сброса пароля не найден.') from exc

        if token_obj.is_expired:
            raise serializers.ValidationError('Токен сброса пароля истёк.')

        attrs['token_obj'] = token_obj
        return attrs
