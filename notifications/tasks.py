from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail


@shared_task(name='send_email')
def send_email(subject: str, message: str, recipient_list: list[str]) -> int:
    return send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=recipient_list,
        fail_silently=False,
    )
