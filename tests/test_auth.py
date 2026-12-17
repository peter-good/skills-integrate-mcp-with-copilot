import os
import unittest
from http.cookies import SimpleCookie
from unittest.mock import patch

from fastapi import HTTPException, Request, Response

from src.app import (
    SESSION_COOKIE,
    TeacherCredentials,
    activities,
    login,
    signup_for_activity,
    unregister_from_activity,
)


def make_request(cookie_value=None):
    headers = []
    if cookie_value is not None:
        headers.append((b"cookie", f"{SESSION_COOKIE}={cookie_value}".encode()))

    scope = {
        "type": "http",
        "method": "GET",
        "scheme": "http",
        "path": "/",
        "query_string": b"",
        "headers": headers,
        "server": ("testserver", 80),
        "client": ("testclient", 1234),
        "http_version": "1.1",
    }

    async def receive():
        return {"type": "http.request", "body": b"", "more_body": False}

    return Request(scope, receive)


class TeacherAuthorizationTests(unittest.TestCase):
    def setUp(self):
        self.environment = patch.dict(
            os.environ,
            {
                "TEACHER_USERNAME": "teacher",
                "TEACHER_PASSWORD": "local-test-password",
                "SESSION_SECRET": "test-session-secret-with-at-least-32-bytes",
            },
            clear=True,
        )
        self.environment.start()
        self.addCleanup(self.environment.stop)

        original_participants = activities["Chess Club"]["participants"][:]
        self.addCleanup(
            activities["Chess Club"].__setitem__,
            "participants",
            original_participants,
        )

    def test_signup_and_unregister_require_teacher_session(self):
        for operation in (signup_for_activity, unregister_from_activity):
            with self.subTest(operation=operation.__name__):
                with self.assertRaises(HTTPException) as error:
                    operation(
                        "Chess Club",
                        "new-student@mergington.edu",
                        make_request(),
                    )
                self.assertEqual(error.exception.status_code, 401)

    def test_login_cookie_authorizes_signup_and_unregister(self):
        response = Response()
        login(
            TeacherCredentials(
                username="teacher",
                password="local-test-password",
            ),
            response,
        )
        cookie = SimpleCookie()
        cookie.load(response.headers["set-cookie"])
        session = cookie[SESSION_COOKIE]

        self.assertTrue(session["httponly"])
        self.assertEqual(session["samesite"], "strict")

        request = make_request(session.value)
        signup_for_activity("Chess Club", "new-student@mergington.edu", request)
        self.assertIn(
            "new-student@mergington.edu",
            activities["Chess Club"]["participants"],
        )
        unregister_from_activity(
            "Chess Club", "new-student@mergington.edu", request
        )

    def test_invalid_credentials_do_not_create_session(self):
        with self.assertRaises(HTTPException) as error:
            login(
                TeacherCredentials(
                    username="teacher",
                    password="incorrect",
                ),
                Response(),
            )
        self.assertEqual(error.exception.status_code, 401)

    def test_missing_server_configuration_fails_closed(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(HTTPException) as error:
                signup_for_activity(
                    "Chess Club", "new-student@mergington.edu", make_request()
                )
        self.assertEqual(error.exception.status_code, 503)


if __name__ == "__main__":
    unittest.main()
