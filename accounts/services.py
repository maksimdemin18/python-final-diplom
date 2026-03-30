from .models import ConfirmationPurpose, ConfirmationToken, User


def issue_registration_token(user: User) -> ConfirmationToken:
    return ConfirmationToken.issue(user=user, purpose=ConfirmationPurpose.REGISTRATION, lifetime_hours=24)


def issue_password_reset_token(user: User) -> ConfirmationToken:
    return ConfirmationToken.issue(user=user, purpose=ConfirmationPurpose.PASSWORD_RESET, lifetime_hours=1)


def build_registration_email(user: User, token: ConfirmationToken) -> tuple[str, str]:
    subject = 'Подтверждение регистрации'
    message = (
        f'Здравствуйте, {user.first_name or user.email}!\n\n'
        'Для завершения регистрации подтвердите email.\n'
        f'Email: {user.email}\n'
        f'Токен подтверждения: {token.token}\n\n'
        'Передайте email и токен на endpoint подтверждения email.'
    )
    return subject, message


def build_password_reset_email(user: User, token: ConfirmationToken) -> tuple[str, str]:
    subject = 'Сброс пароля'
    message = (
        f'Здравствуйте, {user.first_name or user.email}!\n\n'
        'Для сброса пароля используйте токен ниже.\n'
        f'Email: {user.email}\n'
        f'Токен сброса: {token.token}\n\n'
        'Передайте email, токен и новый пароль на endpoint подтверждения сброса пароля.'
    )
    return subject, message
