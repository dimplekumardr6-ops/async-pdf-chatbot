
from email.message import EmailMessage
import aiosmtplib

from app.config import settings


async def send_welcome_email(
    to_email: str,
    username: str
):
    try:
        # 1. Create email message
        message = EmailMessage()

        # 2. Set sender and receiver
        message["From"] = settings.SMTP_USERNAME
        message["To"] = to_email

        # 3. Set email subject
        message["Subject"] = "Welcome to Async PDF Chatbot!"

        # 4. Set plain text email body
        message.set_content(
            f"""
            Hello {username},

            Welcome to Async PDF Chatbot!

            Your account has been successfully registered.

            Thank you for joining us.
            """
        )

        # 5. Set HTML email body
        message.add_alternative(
            f"""
            <!DOCTYPE html>
            <html>
            <body style="margin:0; padding:30px; background-color:#f4f6f8;
                         font-family:Arial,sans-serif;">

                <div style="max-width:550px; margin:auto;
                            background:#ffffff; padding:30px;
                            border-radius:10px;">

                    <h2 style="color:#2563eb; text-align:center;">
                        Welcome to Async PDF Chatbot!
                    </h2>

                    <p style="font-size:16px; color:#333;">
                        Hello <strong>{username}</strong>,
                    </p>

                    <p style="font-size:15px; color:#555; line-height:1.6;">
                        Your account has been successfully registered.
                        We're happy to have you with us!
                    </p>

                    <p style="font-size:15px; color:#555;">
                        You can now log in and start using our application.
                    </p>

                    <div style="margin-top:30px; border-top:1px solid #eee;
                                padding-top:15px; text-align:center;">

                        <p style="font-size:13px; color:#888;">
                            Thank you for joining us!
                        </p>

                        <p style="font-size:12px; color:#aaa;">
                            Async PDF Chatbot Team
                        </p>

                    </div>

                </div>

            </body>
            </html>
            """,
            subtype="html"
        )

        # 6. Send email using Gmail SMTP
        await aiosmtplib.send(
            message,
            hostname=settings.SMTP_HOST,
            port=settings.SMTP_PORT,
            username=settings.SMTP_USERNAME,
            password=settings.SMTP_PASSWORD,
            start_tls=True
        )

        print(f"Welcome email sent to {to_email}")

    except Exception as e:
        print(f"Failed to send welcome email: {e}")
        raise



async def send_password_reset_email(
    to_email: str,
    username: str,
    reset_link: str
):
    try:
        # 1. Create email message
        message = EmailMessage()

        # 2. Set sender and receiver
        message["From"] = settings.SMTP_USERNAME
        message["To"] = to_email

        # 3. Set subject
        message["Subject"] = "Reset Your Password - Async PDF Chatbot"

        # 4. Set plain-text content
        message.set_content(
            f"""
            Hello {username},

            We received a request to reset your password.

            Click the link below to reset your password:

            {reset_link}

            f"This link will expire in {settings.PASSWORD_RESET_TOKEN_EXPIRE_MINUTES} minutes."

            If you did not request this, please ignore this email.

            Async PDF Chatbot Team
                        """
            )

        # 5. Set HTML content
        message.add_alternative(
            f"""
            <!DOCTYPE html>
            <html>
            <body style="font-family:Arial,sans-serif;
                         background-color:#f4f6f8;padding:30px;">

                <div style="max-width:550px;margin:auto;
                            background:#ffffff;padding:30px;
                            border-radius:10px;">

                    <h2 style="color:#2563eb;text-align:center;">
                        Password Reset Request
                    </h2>

                    <p>Hello <strong>{username}</strong>,</p>

                    <p>
                        We received a request to reset your password.
                        Click the button below to continue.
                    </p>

                    <div style="text-align:center;margin:30px 0;">
                        <a href="{reset_link}"
                           style="background-color:#2563eb;
                                  color:white;padding:12px 24px;
                                  text-decoration:none;
                                  border-radius:6px;">
                            Reset Password
                        </a>
                    </div>

                    <p>
                        This link will expire in <strong>{settings.PASSWORD_RESET_TOKEN_EXPIRE_MINUTES} minutes</strong>.
                    </p>

                    <p>
                        If you did not request this, please ignore
                        this email.
                    </p>

                    <hr style="border:0;border-top:1px solid #eee;">

                    <p style="color:#888;text-align:center;
                              font-size:12px;">
                        Async PDF Chatbot Team
                    </p>

                </div>
            </body>
            </html>
            """,
            subtype="html"
        )

        # 6. Send email
        await aiosmtplib.send(
            message,
            hostname=settings.SMTP_HOST,
            port=settings.SMTP_PORT,
            username=settings.SMTP_USERNAME,
            password=settings.SMTP_PASSWORD,
            start_tls=True
        )

        print(f"Password reset email sent to {to_email}")

    except Exception as e:
        print(f"Failed to send password reset email: {e}")
        raise
