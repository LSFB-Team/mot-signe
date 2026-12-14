from app.config import settings
from app.mail_engine import send_email


def _frontend_url() -> str:
    return settings.FRONTEND_URL.rstrip("/")


async def send_mail_validation(jwt_token: str, email: str):
    link = f"{_frontend_url()}/users/validate/{jwt_token}"
    subject = "[MOSI] Validation de votre adresse email"
    text = f"""\
Bonjour !

Merci de vous être inscrit à la plateforme MOSI. Pour valider votre adresse email, veuillez naviguer vers le lien ci-dessous :
{link}

-- L'équipe de MOSI
"""
    text_html = f"""\
<html>
<head></head>
<body>
    <p>Bonjour !</p>
    <p>
        Merci de vous être inscrit à la plateforme MOSI. Pour valider votre adresse email, veuillez naviguer vers le lien ci-dessous :
        <a href="{link}">Valider mon adresse email</a>
    </p>
    <p>-- L'équipe de MOSI</p>
</body>
</html>
"""
    await send_email(email, subject, text, text_html)


async def send_reset_password_email(jwt_token: str, email: str):
    link = f"{_frontend_url()}/users/password_reset/{jwt_token}"
    subject = "[MOSI] Réinitialisation de votre mot de passe"
    text = f"""\
Bonjour !

Une demande de réinitialisation de mot de passe a été faite pour votre compte.
Si vous n'êtes pas à l'origine de cette demande, veuillez ignorer cet email.
Sinon, pour réinitialiser votre mot de passe, veuillez naviguer vers le lien ci-dessous :
{link}

-- L'équipe de MOSI
"""
    text_html = f"""\
<html>
<head></head>
<body>
    <p>Bonjour !</p>
    <p>
        Une demande de réinitialisation de mot de passe a été faite pour votre compte.
        Si vous n'êtes pas à l'origine de cette demande, veuillez ignorer cet email.
        Sinon, pour réinitialiser votre mot de passe, veuillez naviguer vers le lien ci-dessous :
        <a href="{link}">Réinitialiser mon mot de passe</a>
    </p>
    <p>-- L'équipe de MOSI</p>
</body>
</html>
"""
    await send_email(email, subject, text, text_html)
