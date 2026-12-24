"""Free checks that quickstart.py finds the key, hides it and works from any folder. No key, no network.

    python test_quickstart.py
"""

import contextlib
import io
import os
import runpy
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
BROKEN = '{"error":{"type":"AUDIO_CONVERSION_ERROR","message":"ffmpeg version 8\\n  built with gcc"}}'


class Quickstart(unittest.TestCase):
    def start(self, terminal="", folder="", main="", answer=BROKEN):
        """Run a copy of the script up to its first request. Returns the key it sent and the error it printed."""
        sent = []

        def refuse(url, headers=None, **_):
            sent.append(headers["X-API-Key-ID"])
            return mock.Mock(status_code=400, text=answer)

        with tempfile.TemporaryDirectory() as tmp:
            here = Path(tmp) / "71"
            here.mkdir()
            for name in ("quickstart.py", "question.wav"):
                shutil.copy(HERE / name, here)
            (here / ".env").write_text(f"GNANI_API_KEY={folder}\n", encoding="utf-8")
            (Path(tmp) / ".env").write_text(f"GNANI_API_KEY={main}\n", encoding="utf-8")
            error = io.StringIO()
            with (mock.patch.dict(os.environ, {"GNANI_API_KEY": terminal}), mock.patch("requests.post", refuse),
                  mock.patch.object(sys, "argv", ["quickstart.py"]), mock.patch.object(sys, "excepthook"),
                  contextlib.redirect_stderr(error)):
                try:
                    runpy.run_path(str(here / "quickstart.py"), run_name="__main__")
                except SystemExit as stop:
                    error.write(str(stop))
                except Exception as err:
                    sys.excepthook(type(err), err, None)
        return sent, error.getvalue().strip()

    def test_key_is_cleaned(self):
        for messy in (" vach_FAKE1", "vach_FAKE1 ", "'vach_FAKE1'", ' "vach_FAKE1" ', "vach_FAKE1\r\n"):
            self.assertEqual(self.start(terminal=messy)[0], ["vach_FAKE1"], repr(messy))
            self.assertEqual(self.start(folder=messy)[0], ["vach_FAKE1"], repr(messy))

    def test_bad_key_is_never_sent_or_shown(self):
        for bad in ("vach_FA KE1", "vach_FAKE\n1", "vach_FAKEé1", "vach_FAKE1\u200b", "sk-FAKE1"):
            sent, error = self.start(terminal=bad)
            self.assertEqual(sent, [])
            self.assertIn("GNANI_API_KEY should start with vach_", error)
            self.assertNotIn("FA", error)

    def test_an_error_that_repeats_the_key_hides_it(self):
        self.assertNotIn("vach_FAKE1", self.start(terminal="vach_FAKE1", answer="bad key vach_FAKE1")[1])

    def test_which_key_is_used(self):
        self.assertEqual(self.start(main="vach_MAIN")[0], ["vach_MAIN"])  # an empty key in the folder hides nothing
        self.assertEqual(self.start(folder="vach_OWN", main="vach_MAIN")[0], ["vach_OWN"])
        self.assertEqual(self.start("vach_TERMINAL", "vach_OWN", "vach_MAIN")[0], ["vach_TERMINAL"])
        self.assertEqual(self.start(), ([], "Error: Set GNANI_API_KEY in your environment or in a .env file."))

    def test_damaged_recording_gives_one_line(self):
        error = self.start(terminal="vach_FAKE1")[1]  # the current folder is not the script's, so paths are checked too
        self.assertEqual(len(error.splitlines()), 1)
        self.assertIn("question.wav could not be read", error)


if __name__ == "__main__":
    unittest.main()
