import os
import smtplib
from email.message import EmailMessage

SMTP_HOST = os.getenv("SMTP_HOST")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")
EMAIL_FROM = os.getenv("EMAIL_FROM", SMTP_USER)


def send_login_email(to_email: str, user_name: str) -> bool:
    """Send a login notification email to the user."""
    if not SMTP_HOST or not SMTP_USER or not SMTP_PASSWORD or not EMAIL_FROM:
        print("Email not sent: SMTP configuration is missing.")
        return False

    subject = "Spendwise Login Notification"
    body = f"Hello {user_name},\n\nYou have successfully logged in to Spendwise. If this was not you, please secure your account immediately.\n\nThank you,\nSpendwise Team"

    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = EMAIL_FROM
    message["To"] = to_email
    message.set_content(body)

    try:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as smtp:
            smtp.starttls()
            smtp.login(SMTP_USER, SMTP_PASSWORD)
            smtp.send_message(message)
        print(f"Login email sent to {to_email}")
        return True
    except Exception as exc:
        print(f"Failed to send login email to {to_email}: {exc}")
        return False
