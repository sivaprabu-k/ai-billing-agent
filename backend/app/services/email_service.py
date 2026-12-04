import smtplib
import ssl
from email.message import EmailMessage
from app.config import settings


def send_email(
    recipient: str,
    subject: str,
    message: str,
) -> bool:
    """Send a plain-text email using SMTP."""

    if not settings.SMTP_HOST:
        raise RuntimeError("SMTP host is not configured")

    if not settings.SMTP_FROM_EMAIL:
        raise RuntimeError("SMTP sender email is not configured")

    try:
        email = EmailMessage()

        email["From"] = settings.SMTP_FROM_EMAIL
        email["To"] = recipient
        email["Subject"] = subject

        email.set_content(message)

        with smtplib.SMTP(
            settings.SMTP_HOST,
            settings.SMTP_PORT,
            timeout=settings.SMTP_TIMEOUT_SECONDS,
        ) as server:

            if settings.SMTP_USE_TLS:
                server.starttls(
                    context=ssl.create_default_context()
                )

            if settings.SMTP_USERNAME:
                server.login(
                    settings.SMTP_USERNAME,
                    settings.SMTP_PASSWORD,
                )

            server.send_message(email)

        return True

    except (smtplib.SMTPException, OSError) as exc:
        raise RuntimeError(
            "Failed to send email notification"
        ) from exc
