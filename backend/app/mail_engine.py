import logging
from email.message import EmailMessage

import aiosmtplib

from app.config import settings


logger = logging.getLogger(__name__)


def _smtp_client() -> aiosmtplib.SMTP:
    """Returns an SMTP client configured from the settings (not connected yet)."""
    return aiosmtplib.SMTP(
        hostname=settings.MAIL_HOST,
        port=settings.MAIL_PORT,
        use_tls=settings.MAIL_SECURITY == "ssl",
        start_tls=True if settings.MAIL_SECURITY == "starttls" else False,
        timeout=15,
    )


async def _login_if_needed(smtp: aiosmtplib.SMTP) -> None:
    if settings.MAIL_PASSWORD:
        await smtp.login(settings.MAIL_USERNAME, settings.MAIL_PASSWORD)


async def check_smtp_connection() -> None:
    """Connects (and logs in, if a password is set) to the SMTP server. Raises on failure."""
    async with _smtp_client() as smtp:
        await _login_if_needed(smtp)


async def send_email(recipient: str, subject: str, body: str, body_html: str) -> None:
    """Sends a multipart (text + HTML) email using the configured SMTP server."""
    message = EmailMessage()
    message["From"] = settings.MAIL_ADDRESS
    message["To"] = recipient
    message["Subject"] = subject
    message.set_content(body)
    message.add_alternative(body_html, subtype="html")

    async with _smtp_client() as smtp:
        await _login_if_needed(smtp)
        await smtp.send_message(message)

    logger.info("Email '%s' sent.", subject)
