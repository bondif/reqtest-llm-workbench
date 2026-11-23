import time
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
MAILCATCHER_URL = "http://localhost:1080"

@pytest.fixture(scope="module")
def user_email():
    return "test15@example.com"

def test_password_recovery_email_sent(user_email):
    """
    Test that a password recovery request triggers an email to the user.
    """
    # 1. Register the user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": user_email,
        "password": "TestPassword123",
        "full_name": "Test User"
    }
    signup_resp = requests.post(signup_url, json=signup_payload, timeout=20)
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"

    # 2. Request password recovery
    recovery_url = f"{BASE_URL}/api/v1/password-recovery/{user_email}"
    recovery_resp = requests.post(recovery_url, timeout=20)
    assert recovery_resp.status_code == 200, f"Recovery request failed: {recovery_resp.text}"
    recovery_json = recovery_resp.json()
    assert recovery_json.get("message") == "Password recovery email sent", (
        f"Unexpected recovery message: {recovery_json}"
    )

    # 3. Verify email was sent via mailcatcher
    # Wait up to 5 seconds for the email to appear
    email_found = False
    for _ in range(10):
        mail_resp = requests.get(f"{MAILCATCHER_URL}/messages", timeout=20)
        assert mail_resp.status_code == 200, f"Mailcatcher GET failed: {mail_resp.text}"
        messages = mail_resp.json()
        for msg in messages:
            # 'to' can be a string or a list; handle both
            to_field = msg.get("to", "")
            if isinstance(to_field, list):
                recipients = to_field
            else:
                recipients = [to_field]
            if user_email in recipients:
                email_found = True
                break
        if email_found:
            break
        time.sleep(0.5)  # small delay before retrying

    assert email_found, f"No email found for {user_email} in mailcatcher messages."
