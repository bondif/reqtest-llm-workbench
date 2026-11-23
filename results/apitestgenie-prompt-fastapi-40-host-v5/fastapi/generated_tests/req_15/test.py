import json
import time
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
MAILCATCHER_URL = "http://localhost:1080/messages"
TEST_EMAIL = "test15@example.com"
TEST_PASSWORD = "Password123!"
TEST_FULL_NAME = "Test User"

def test_password_recovery_email_sent():
    """
    Test that a user can be registered and a password recovery email is sent.
    """
    # 1. Register a new user
    signup_payload = {
        "email": TEST_EMAIL,
        "password": TEST_PASSWORD,
        "full_name": TEST_FULL_NAME
    }
    signup_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=signup_payload,
        timeout=20
    )
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    signup_data = signup_resp.json()
    assert signup_data.get("email") == TEST_EMAIL, "Returned email does not match"

    # 2. Request password recovery
    recovery_resp = requests.post(
        f"{BASE_URL}/api/v1/password-recovery/{TEST_EMAIL}",
        timeout=20
    )
    assert recovery_resp.status_code == 200, f"Password recovery failed: {recovery_resp.text}"
    recovery_data = recovery_resp.json()
    assert recovery_data.get("message") == "Password recovery email sent", \
        f"Unexpected recovery message: {recovery_data}"

    # 3. Verify email was sent via Mailcatcher
    # Wait a short moment to allow the email to be queued
    time.sleep(1)

    mail_resp = requests.get(MAILCATCHER_URL, timeout=20)
    assert mail_resp.status_code == 200, f"Mailcatcher fetch failed: {mail_resp.text}"
    messages = mail_resp.json()
    # Find a message addressed to the test email
    matching_msgs = [
        msg for msg in messages
        if msg.get("to") == TEST_EMAIL or (isinstance(msg.get("to"), list) and TEST_EMAIL in msg.get("to"))
    ]
    assert matching_msgs, f"No email found for {TEST_EMAIL} in Mailcatcher messages"
    # Optional: verify that the subject or body contains expected text
    # For example, check that the subject includes "Password Recovery"
    # (uncomment if needed)
    # for msg in matching_msgs:
    #     assert "Password Recovery" in msg.get("subject", ""), "Subject does not contain expected text"

    # If we reach this point, all assertions passed
    print(f"Password recovery email successfully sent to {TEST_EMAIL}")
