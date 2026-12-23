from __future__ import annotations

import hashlib
import secrets
import smtplib
from email.message import EmailMessage

from app.core.config import settings


def generate_otp() -> str:
    """Generate a cryptographically secure 6-digit numeric OTP."""
    return f"{secrets.randbelow(900000) + 100000:06d}"


def hash_otp(otp: str, email: str) -> str:
    salted = f"{settings.SECRET_KEY}:{email.lower().strip()}:{otp.strip()}"
    return hashlib.sha256(salted.encode("utf-8")).hexdigest()


def is_smtp_configured() -> bool:
    return bool(settings.SMTP_HOST and settings.SMTP_USER and settings.SMTP_PASSWORD)


def send_verification_otp(to_email: str, full_name: str, otp_code: str) -> dict[str, str | bool]:
    """
    Send a 6-digit email verification OTP via SMTP when configured.
    In local environments without SMTP credentials, prints the OTP to the
    backend console so registration/verification can still be tested cleanly.
    """
    if not is_smtp_configured():
        print(
            f"\n[JanMitra AI · Email Verification OTP]\n"
            f"  Recipient : {to_email}\n"
            f"  OTP Code  : {otp_code}\n"
            f"  Expires   : 10 minutes\n"
            f"  Note      : Configure SMTP_HOST/SMTP_USER/SMTP_PASSWORD in .env for real email delivery.\n",
            flush=True,
        )
        return {
            "email_sent": False,
            "delivery_mode": "console",
            "message": "SMTP is not configured locally. Your 6-digit verification code has been logged to the backend server console.",
        }

    msg = EmailMessage()
    msg["Subject"] = "JanMitra AI — Verify Your Email Address"
    msg["From"] = settings.SMTP_FROM or settings.SMTP_USER
    msg["To"] = to_email
    msg.set_content(
        f"Hello {full_name},\n\n"
        f"Welcome to JanMitra AI! Use the following 6-digit verification code to verify your email address:\n\n"
        f"    {otp_code}\n\n"
        f"This code expires in 10 minutes. If you did not request this, you can safely ignore this email.\n\n"
        f"— JanMitra AI Team\n"
        f"Independent Citizen Assistance Platform"
    )

    try:
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=15) as server:
            server.starttls()
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.send_message(msg)
        return {
            "email_sent": True,
            "delivery_mode": "smtp",
            "message": f"A 6-digit verification code has been sent to {to_email}.",
        }
    except Exception as exc:
        print(
            f"[JanMitra AI · SMTP Fallback OTP] Failed to send email ({type(exc).__name__}). "
            f"Recipient: {to_email} | OTP Code: {otp_code}",
            flush=True,
        )
        return {
            "email_sent": False,
            "delivery_mode": "console_fallback",
            "message": "Could not deliver via SMTP; your 6-digit verification code was logged to the backend server console.",
        }
