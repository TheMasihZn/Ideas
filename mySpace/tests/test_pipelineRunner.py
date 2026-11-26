"""Tests for pipelineRunner: a job waits at a false condition and resumes when it turns true."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEMP = tempfile.mkdtemp()
os.environ["MYSPACE_STATE"] = TEMP
sys.path.insert(0, str(HERE.parent / "pipelineRunner"))
import pipelineRunner as runner  # noqa: E402


class DeferredPipelineTests(unittest.TestCase):
    def test_waitsThenRuns(self):
        with tempfile.TemporaryDirectory() as root:
            root = Path(root)
            inbox, backup = root / "inbox", root / "backup"
            inbox.mkdir()
            video = inbox / "clip.mp4"
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc=duration=15:size=160x90:rate=10",
                            "-pix_fmt", "yuv420p", str(video)], check=True)
            pipeline = {
                "name": "testPipe",
                "nodes": [
                    {"id": "in", "type": "newFile", "settings": {"folder": str(inbox), "pattern": "*.mp4"}},
                    {"id": "trim", "type": "trimEnd", "settings": {"seconds": 10}},
                    {"id": "online", "type": "whenOnline"},
                    {"id": "copy", "type": "copyTo", "settings": {"folder": str(backup)}},
                ],
                "links": [{"from": "in", "to": "trim"}, {"from": "trim", "to": "online"},
                          {"from": "online", "to": "copy"}],
            }
            path = root / "pipe.json"
            path.write_text(json.dumps(pipeline))

            runner.CONDITIONS["whenOnline"] = lambda: False
            runner.run(path, log=lambda *_: None)
            queue = json.loads(runner.QUEUE.read_text())
            self.assertEqual(len(queue), 1)
            self.assertEqual(queue[0]["waitingFor"], "whenOnline")
            self.assertFalse(backup.exists())
            trimmed = Path(queue[0]["file"])
            self.assertAlmostEqual(runner.mediaDuration(trimmed), 5.0, delta=0.6)
            self.assertAlmostEqual(runner.mediaDuration(video), 15.0, delta=0.2)  # original untouched

            runner.run(path, log=lambda *_: None)          # still offline: still waiting, not duplicated
            self.assertEqual(len(json.loads(runner.QUEUE.read_text())), 1)

            runner.CONDITIONS["whenOnline"] = lambda: True
            runner.run(path, log=lambda *_: None)
            self.assertEqual(json.loads(runner.QUEUE.read_text()), [])
            self.assertTrue((backup / trimmed.name).exists())


if __name__ == "__main__":
    unittest.main()
