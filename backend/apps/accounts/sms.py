"""
SMS delivery for OTP — provider-agnostic.

Set OTP_PROVIDER in the environment (.env):
  console  -> default; prints the OTP to the server console (dev/testing, no keys)
  twilio   -> real SMS via Twilio
  msg91    -> real SMS via MSG91

Provider-specific credentials are read from the environment (see each function).
Imports for third-party SDKs are lazy so the app runs with zero extra installs
in console mode.
"""
import logging
import os

logger = logging.getLogger("otp")


def send_otp_sms(phone, code):
    """Send the OTP to `phone`. Returns True on success, raises on hard failure."""
    provider = os.environ.get("OTP_PROVIDER", "console").lower()
    message = f"Your RestoMax verification code is {code}. Valid for 5 minutes."

    if provider == "twilio":
        return _send_twilio(phone, message)
    if provider == "msg91":
        return _send_msg91(phone, code)
    return _send_console(phone, code, message)


def _send_console(phone, code, message):
    line = f"\n=== [DEV OTP] to {phone}: {code} ===\n{message}\n"
    print(line)
    logger.info("OTP for %s = %s (console mode)", phone, code)
    return True


def _send_twilio(phone, message):
    """
    Requires:  pip install twilio
    Env:       TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_FROM_NUMBER
    Phone must be E.164 (e.g. +9198XXXXXXXX).
    """
    from twilio.rest import Client  # lazy import
    sid = os.environ["TWILIO_ACCOUNT_SID"]
    token = os.environ["TWILIO_AUTH_TOKEN"]
    from_number = os.environ["TWILIO_FROM_NUMBER"]
    client = Client(sid, token)
    client.messages.create(body=message, from_=from_number, to=phone)
    return True


def _send_msg91(phone, code):
    """
    Requires:  pip install requests
    Env:       MSG91_AUTH_KEY, MSG91_TEMPLATE_ID, (optional) MSG91_SENDER
    MSG91 uses OTP templates; `code` is injected as the template variable.
    Phone is the number with country code, no '+' (e.g. 9198XXXXXXXX).
    """
    import requests  # lazy import
    auth_key = os.environ["MSG91_AUTH_KEY"]
    template_id = os.environ["MSG91_TEMPLATE_ID"]
    mobile = phone.lstrip("+")
    resp = requests.post(
        "https://control.msg91.com/api/v5/otp",
        params={"template_id": template_id, "mobile": mobile, "otp": code},
        headers={"authkey": auth_key, "Content-Type": "application/json"},
        timeout=10,
    )
    resp.raise_for_status()
    return True
