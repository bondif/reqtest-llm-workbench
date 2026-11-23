import time

import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
MAILCATCHER_URL = "http://localhost:1080/messages"
TIMEOUT = 20  # seconds


@pytest.fixture
def session():
    """Provide a requests.Session with default timeout."""
    return requests.Session()


def get_mailcatcher_messages(session: requests.Session):
    """Retrieve the list of messages from MailCatcher."""
    resp = session.get(MAILCATCHER_URL, timeout=TIMEOUT)
    resp.raise_for_status()
    return resp.json()


def test_password_recovery_email_sent(session: requests.Session):
    """
    Test that a password recovery email is sent after user registration.

    This test covers the following requirement:
    - Register a normal user with email test15@example.com via POST /api/v1/users/signup.
    - Request a password recovery email via POST /api/v1/password-recovery/{email}.
    - Verify that the API responds with HTTP status code 200, a JSON message
      'Password recovery email sent', and that an email was actually sent to the
      correct recipient via the mailcatcher service.
    """
    email = "test15@example.com"
    password = "Password123"
    full_name = "Test User"

    # 1. Register the user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {"email": email, "password": password, "full_name": full_name}
    signup_resp = session.post(signup_url, json=signup_payload, timeout=TIMEOUT)
    assert signup_resp.status_code == 200, (
        f"Signup failed: status {signup_resp.status_code}, "
        f"body {signup_resp.text}"
    )
    signup_data = signup_resp.json()
    # The UserPublic schema requires 'id' and 'email'; check for 'id' as a minimal assertion.
    assert "id" in signup_data, "Signup response missing user id"

    # 2. Capture mailcatcher state before recovery request
    before_messages = get_mailcatcher_messages(session)
    before_count = len(before_messages)

    # 3. Request password recovery
    recovery_url = f"{BASE_URL}/api/v1/password-recovery/{email}"
    recovery_resp = session.post(recovery_url, timeout=TIMEOUT)
    assert recovery_resp.status_code == 200, (
        f"Password recovery failed: status {recovery_resp.status_code}, "
        f"body {recovery_resp.text}"
    )
    recovery_data = recovery_resp.json()
    assert recovery_data.get("message") == "Password recovery email sent", (
        f"Unexpected recovery message: {recovery_data.get('message')}"
    )

    # 4. Allow time for MailCatcher to process the email
    time.sleep(1)

    # 5. Capture mailcatcher state after recovery request
    after_messages = get_mailcatcher_messages(session)
    after_count = len(after_messages)
    # Ensure at least one new message was added
    assert after_count > before_count, (
        "No new email was sent to MailCatcher after password recovery request"
    )

    # 6. Verify that an email was sent to the correct recipient
    email_sent = False
    for msg in after_messages:
        to_field = msg.get("to")
        # MailCatcher may return 'to' as a string or a list of strings
        if isinstance(to_field, str):
            if email in to_field:
                email_sent = True
                break
        elif isinstance(to_field, list):
            if email in to_field:
                email_sent = True
                break
    assert email_sent, f"No email found in MailCatcher messages addressed to {email}"
