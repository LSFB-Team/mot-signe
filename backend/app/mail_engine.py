import aiosmtplib
from email.message import EmailMessage

from app.config import settings


async def check_smtp_connection():
    async with aiosmtplib.SMTP(
            hostname=settings.MAIL_HOST,
            port=settings.MAIL_PORT,
            use_tls=True,
    ) as smtp:
        await smtp.login(settings.MAIL_ADDRESS, settings.MAIL_PASSWORD)


async def send_email(recipient: str, subject: str, body: str, body_html: str):
    """
    Sends an email using the configured SMTP server.
    """
    message = EmailMessage()
    message["From"] = settings.MAIL_ADDRESS
    message["To"] = recipient
    message["Subject"] = subject
    message.set_content(body)
    message.add_alternative(body_html, subtype="html")

    async with aiosmtplib.SMTP(
        hostname=settings.MAIL_HOST,
        port=settings.MAIL_PORT,
        use_tls=True,  # Most modern mail servers require TLS
    ) as smtp:
        await smtp.login(settings.MAIL_ADDRESS, settings.MAIL_PASSWORD)
        await smtp.send_message(message)

    print(f"Email sent to {recipient}")