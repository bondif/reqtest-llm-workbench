import time

import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
MAILCATCHER_URL = "http://localhost:1080/messages"
TIMEOUT = 20  # seconds per request


def test_password_recovery_email_sent():
    """
    Test that a normal user can register, request a password recovery email,
    receive a 200 response with the expected message, and that an email is
    actually sent to the correct recipient via the mailcatcher service.
    """
    email = "test15@example.com"
    password = "TestPassword123!"

    # 1. Register a new user
    signup_payload = {"email": email, "password": password}
    signup_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=signup_payload,
        timeout=TIMEOUT,
    )
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    signup_data = signup_resp.json()
    assert "email" in signup_data, "Signup response missing 'email'"
    assert signup_data["email"] == email, "Signup response email mismatch"
    assert "id" in signup_data, "Signup response missing 'id'"

    # 2. Request password recovery
    recovery_resp = requests.post(
        f"{BASE_URL}/api/v1/password-recovery/{email}",
        timeout=TIMEOUT,
    )
    assert recovery_resp.status_code == 200, f"Password recovery failed: {recovery_resp.text}"
    recovery_data = recovery_resp.json()
    assert (
        recovery_data.get("message") == "Password recovery email sent"
    ), f"Unexpected recovery message: {recovery_data.get('message')}"

    # 3. Verify that an email was sent to the correct recipient via mailcatcher
    # Mailcatcher is not part of the OpenAPI spec; we poll for up to 5 seconds.
    found = False
    for _ in range(10):  # 10 * 0.5s = 5s
        mail_resp = requests.get(MAILCATCHER_URL, timeout=TIMEOUT)
        assert mail_resp.status_code == 200, f"Mailcatcher request failed: {mail_resp.text}"
        messages = mail_resp.json()
        # Each message is expected to have a 'to' field; we check for the target email.
        if any(msg.get("to") == email for msg in messages):
            found = True
            break
        time.sleep(0.5)

    assert found, f"No password recovery email found for {email} in mailcatcher"
    # Optional: verify that the email subject or body contains expected content.
    # The OpenAPI spec does not define the email format, so we only check the recipient.
