from app.mail_engine import send_email
from email.message import EmailMessage
import os

website_url = os.environ.get("WEBSITE_URL", "https://mot-signe.be")


async def send_mail_validation(jwt_token: str, email: str):
    subject = "[MOSI] Validation de votre code"
    text = f"""\
    Bonjour!

    Merci de vous être inscrit à la plateforme de MOSI. Pour valider votre adresse email, veuillez naviguer vers le lien ci-dessous :
    {website_url}/users/validate/{jwt_token}

    -- L'équipe de MOSI
    """
    text_html = f"""\
        <html>
        <head></head>
        <body>
            <p>Bonjour!</p>
            <p>
                Merci de vous être inscrit à la plateforme de MOSI. Pour valider votre adresse email, veuillez naviguer vers le lien ci-dessous :
                <a href="{website_url}/users/validate/{jwt_token}">Valider mon adresse email</a>
            </p>
            <p>-- L'équipe de MOSI</p>
        </body>
        </html>
        """
    await send_email(email, subject, text, text_html)


async def send_reset_password_email(jwt_token: str, email: str):
    subject = "[MOSI] Réinitilisation de votre mot de passe"
    text = f"""\
    Bonjour!

    Une demande de réinitialisation de mot de passe a été faite pour votre compte. 
    Si vous n'êtes pas à l'origine de cette demande, veuillez ignorer cet email. 
    Sinon, pour réinitialiser votre mot de passe, veuillez naviguer vers le lien ci-dessous :
    {website_url}/users/password_reset/{jwt_token}

    -- L'équipe de MOSI
    """

    text_html = f"""\
        <html>
        <head></head>
        <body>
            <p>Bonjour!</p>
            <p>
                Une demande de réinitialisation de mot de passe a été faite pour votre compte. 
                Si vous n'êtes pas à l'origine de cette demande, veuillez ignorer cet email. 
                Sinon, pour réinitialiser votre mot de passe, veuillez naviguer vers le lien ci-dessous :
                <a href="{website_url}/users/password_reset/{jwt_token}">Réinitialiser mon mot de passe</a>
            </p>
            <p>-- L'équipe de MOSI</p>
        </body>
        </html>
        """

    await send_email(email, subject, text, text_html)
