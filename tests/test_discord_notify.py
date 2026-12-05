import contextlib
import io
import json
from pathlib import Path
import runpy
import sys
import unittest
from unittest.mock import patch
import urllib.error
import urllib.parse


SCRIPT = Path(__file__).resolve().parents[1] / "discord_notify.py"
WEBHOOK = "https://discord.com/api/webhooks/example/token?thread_id=123&wait=false"


class DeliveryTests(unittest.TestCase):
    def run_notifier(self, response=None, error=None):
        stdout = io.StringIO()
        stderr = io.StringIO()
        exit_code = 0
        with (
            patch.object(sys, "argv", [str(SCRIPT), "Codex", "completed"]),
            patch.object(sys, "stdin", io.StringIO("{}")),
            patch.object(Path, "read_text", return_value=WEBHOOK),
            patch("urllib.request.urlopen", side_effect=error,
                  return_value=io.BytesIO(response or b"")) as urlopen,
            contextlib.redirect_stdout(stdout),
            contextlib.redirect_stderr(stderr),
        ):
            try:
                runpy.run_path(str(SCRIPT), run_name="__main__")
            except SystemExit as exc:
                exit_code = exc.code
        return exit_code, stdout.getvalue(), stderr.getvalue(), urlopen

    def test_saved_message_is_required_and_query_parameters_are_preserved(self):
        code, stdout, stderr, urlopen = self.run_notifier(b'{"id":"saved-message"}')
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(stdout), {})
        self.assertEqual(stderr, "")
        request = urlopen.call_args.args[0]
        query = urllib.parse.parse_qs(urllib.parse.urlsplit(request.full_url).query)
        self.assertEqual(query, {"thread_id": ["123"], "wait": ["true"]})

    def test_network_failure_returns_failure_instead_of_success(self):
        code, stdout, stderr, _ = self.run_notifier(
            error=urllib.error.URLError("Connection refused")
        )
        self.assertEqual(code, 1)
        self.assertEqual(stdout, "")
        self.assertIn("Discord notification failed:", stderr)

    def test_response_without_message_id_returns_failure(self):
        code, _, stderr, _ = self.run_notifier(b"{}")
        self.assertEqual(code, 1)
        self.assertIn("Discord did not confirm a saved message.", stderr)

    def test_empty_response_returns_failure(self):
        code, _, stderr, _ = self.run_notifier(b"")
        self.assertEqual(code, 1)
        self.assertIn("Discord notification failed:", stderr)


if __name__ == "__main__":
    unittest.main()
