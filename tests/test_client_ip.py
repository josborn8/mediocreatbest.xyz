"""Tests for the django-axes client IP resolver.

Behind Caddy the trustworthy client IP is the last X-Forwarded-For hop; a
client-supplied prefix must not be able to forge it.
"""

from __future__ import annotations

from django.test import RequestFactory, TestCase

from mabxyz import client_ip as client_ip_module
from mabxyz.client_ip import client_ip


class ClientIPTest(TestCase):
    def setUp(self) -> None:
        self.factory = RequestFactory()
        self._orig = client_ip_module._BEHIND_PROXY
        self.addCleanup(setattr, client_ip_module, "_BEHIND_PROXY", self._orig)

    def _req(self, *, xff=None, remote="10.0.0.1"):
        headers = {"REMOTE_ADDR": remote}
        if xff is not None:
            headers["HTTP_X_FORWARDED_FOR"] = xff
        return self.factory.get("/admin/login/", **headers)

    def test_behind_proxy_uses_last_forwarded_hop(self) -> None:
        client_ip_module._BEHIND_PROXY = True
        # Attacker prepends a fake IP; Caddy appends the real client last.
        req = self._req(xff="1.2.3.4, 203.0.113.9")
        self.assertEqual(client_ip(req), "203.0.113.9")

    def test_behind_proxy_single_hop(self) -> None:
        client_ip_module._BEHIND_PROXY = True
        self.assertEqual(client_ip(self._req(xff="203.0.113.9")), "203.0.113.9")

    def test_behind_proxy_without_header_falls_back_to_remote_addr(self) -> None:
        client_ip_module._BEHIND_PROXY = True
        self.assertEqual(client_ip(self._req(remote="10.0.0.5")), "10.0.0.5")

    def test_not_behind_proxy_ignores_spoofable_header(self) -> None:
        client_ip_module._BEHIND_PROXY = False
        req = self._req(xff="1.2.3.4", remote="10.0.0.7")
        self.assertEqual(client_ip(req), "10.0.0.7")
