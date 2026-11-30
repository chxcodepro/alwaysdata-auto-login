"""Offline fixtures for the login form and authenticated-page checks."""

import unittest
from unittest.mock import patch

from scripts.alwaysdata_login import AdminPage, login, require_authenticated


LOGIN_FORM = """
<form id="form-login" method="post" action="/login/">
  <input name="csrfmiddlewaretoken" value="csrf-fixture">
  <input type="email" name="login">
  <input type="password" name="password">
</form>
"""
ADMIN_HOME = '<a href="/user/">Profile</a><a href="/logout/">Log out</a>'


class LoginChecks(unittest.TestCase):
    def test_extracts_csrf_and_rejects_login_page(self):
        page = AdminPage(LOGIN_FORM)
        self.assertEqual(page.csrf_token, "csrf-fixture")
        with self.assertRaises(RuntimeError):
            require_authenticated(page)

    def test_rejects_challenge_and_error_pages(self):
        for html in ("Enter your TOTP code", "Service unavailable", LOGIN_FORM + ADMIN_HOME):
            with self.subTest(html=html), self.assertRaises(RuntimeError):
                require_authenticated(AdminPage(html))

    def test_accepts_authenticated_page(self):
        require_authenticated(AdminPage(ADMIN_HOME))

    @patch("scripts.alwaysdata_login.read_page")
    def test_submits_login_and_checks_admin_home(self, read):
        read.side_effect = [AdminPage(LOGIN_FORM), AdminPage(ADMIN_HOME), AdminPage(ADMIN_HOME)]
        login("user@example.com", "password-fixture")
        request = read.call_args_list[1].args[1]
        self.assertEqual(request.get_method(), "POST")
        self.assertIn(b"csrfmiddlewaretoken=csrf-fixture", request.data)
        self.assertIn(b"login=user%40example.com", request.data)
        self.assertIn(b"password=password-fixture", request.data)
        self.assertEqual(read.call_args_list[2].args[1], "https://admin.alwaysdata.com/")


if __name__ == "__main__":
    unittest.main()
