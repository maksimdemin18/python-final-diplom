
import uuid
from datetime import timedelta

from django.contrib.auth.base_user import BaseUserManager
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class UserManager(BaseUserManager):
    use_in_migrations = True

    def _create_user(self, email, password, **extra_fields):
        if not email:
            raise ValueError('The given email must be set')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', False)
        extra_fields.setdefault('is_superuser', False)
        extra_fields.setdefault('type', UserType.BUYER)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email, password, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('type', UserType.BUYER)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self._create_user(email, password, **extra_fields)


class UserType(models.TextChoices):
    SHOP = 'shop', 'Магазин'
    BUYER = 'buyer', 'Покупатель'


class User(AbstractUser):
    username = None
    email = models.EmailField('Email', unique=True)
    company = models.CharField('Компания', max_length=255, blank=True)
    position = models.CharField('Должность', max_length=255, blank=True)
    type = models.CharField('Тип пользователя', max_length=5, choices=UserType.choices, default=UserType.BUYER)
    email_confirmed = models.BooleanField('Email подтверждён', default=False)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []
    objects = UserManager()

    def __str__(self) -> str:
        return self.email


class ConfirmationPurpose(models.TextChoices):
    REGISTRATION = 'registration', 'Подтверждение регистрации'
    PASSWORD_RESET = 'password_reset', 'Сброс пароля'


class ConfirmationToken(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='confirmation_tokens')
    purpose = models.CharField(max_length=32, choices=ConfirmationPurpose.choices)
    token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    expires_at = models.DateTimeField()
    is_used = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self) -> str:
        return f'{self.user.email} - {self.purpose}'

    @property
    def is_expired(self) -> bool:
        return timezone.now() >= self.expires_at

    @classmethod
    def issue(cls, user: User, purpose: str, lifetime_hours: int = 24) -> 'ConfirmationToken':
        return cls.objects.create(
            user=user,
            purpose=purpose,
            expires_at=timezone.now() + timedelta(hours=lifetime_hours),
        )
