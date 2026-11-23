import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
MAILCATCHER_URL = "http://localhost:1080/messages"
TEST_EMAIL = "test15@example.com"
TEST_PASSWORD = "TestPassword123"
TEST_FULL_NAME = "Test User"

def test_password_recovery_email_sent():
    """
    1. Register a new user.
    2. Request password recovery for that user.
    3. Verify API response.
    4. Verify an email was sent to the correct recipient via MailCatcher.
    """
    # 1. Register user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": TEST_EMAIL,
        "password": TEST_PASSWORD,
        "full_name": TEST_FULL_NAME
    }
    signup_headers = {"Content-Type": "application/json"}
    signup_resp = requests.post(
        signup_url,
        json=signup_payload,
        headers=signup_headers,
        timeout=20
    )
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"

    # 2. Request password recovery
    recovery_url = f"{BASE_URL}/api/v1/password-recovery/{TEST_EMAIL}"
    recovery_resp = requests.post(
        recovery_url,
        timeout=20
    )
    assert recovery_resp.status_code == 200, f"Password recovery failed: {recovery_resp.text}"
    recovery_data = recovery_resp.json()
    assert recovery_data.get("message") == "Password recovery email sent", \
        f"Unexpected recovery message: {recovery_data}"

    # 3. Verify email sent via MailCatcher
    mail_resp = requests.get(MAILCATCHER_URL, timeout=20)
    assert mail_resp.status_code == 200, f"MailCatcher request failed: {mail_resp.text}"
    messages = mail_resp.json()
    assert isinstance(messages, list), "MailCatcher response is not a list"

    # Check that at least one message was sent to the test email
    email_sent = False
    for msg in messages:
        # MailCatcher may return 'to' as a string or a list of strings
        to_field = msg.get("to")
        if isinstance(to_field, list):
            if TEST_EMAIL in to_field:
                email_sent = True
                break
        elif isinstance(to_field, str):
            if to_field == TEST_EMAIL:
                email_sent = True
                break

    assert email_sent, f"No email was sent to {TEST_EMAIL} via MailCatcher"
