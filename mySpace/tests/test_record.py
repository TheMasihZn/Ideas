"""Tests for the .record format.  Run: python -m pytest mySpace/tests  (or python mySpace/tests/test_record.py)"""
import json
import random
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "recordFormat"))
import record  # noqa: E402

EXAMPLES = HERE.parent / "recordFormat" / "examples"


def randomTree(rng: random.Random) -> dict:
    tree = {}
    for index in range(rng.randint(0, 12)):
        tree[f"n{rng.randint(0, 15)}"] = {"kind": rng.choice(["text", "button", "box"]),
                                          "x": rng.randint(0, 9), "y": rng.randint(0, 9),
                                          "w": 5, "h": 5, **({"text": str(index)} if rng.random() < .5 else {})}
    return tree


class EntropyFrameTests(unittest.TestCase):
    def test_previousPlusDifferenceIsCurrent(self):
        rng = random.Random(7)
        for _ in range(500):
            previous, current = randomTree(rng), randomTree(rng)
            self.assertEqual(record.addDifference(previous, record.difference(previous, current)), current)

    def test_noChangeMeansNoFrame(self):
        with tempfile.TemporaryDirectory() as folder:
            writer = record.RecordWriter(Path(folder) / "a.record", 100, 100)
            tree = {"a": {"kind": "text", "x": 0, "y": 0, "w": 1, "h": 1, "text": "hi"}}
            self.assertTrue(writer.append(tree, 0))
            self.assertFalse(writer.append(dict(tree), 1))
            self.assertEqual(writer.manifest["frames"], 1)
            self.assertEqual(writer.manifest["skippedUnchanged"], 1)

    def test_readerRebuildsEveryFrame(self):
        rng = random.Random(3)
        trees = [randomTree(rng) for _ in range(20)]
        with tempfile.TemporaryDirectory() as folder:
            writer = record.RecordWriter(Path(folder) / "b.record", 10, 10)
            kept = [tree for t, tree in enumerate(trees) if writer.append(tree, t)]
            reader = record.RecordReader(Path(folder) / "b.record")
            for n, tree in enumerate(kept):
                self.assertEqual(reader.frame(n), tree)


class AndroidImportTests(unittest.TestCase):
    def test_typingIsASmallDifference(self):
        dumps = sorted(EXAMPLES.glob("chatDump*.xml"))
        self.assertGreaterEqual(len(dumps), 5)
        before, _, _ = record.fromUiautomatorXml(dumps[3].read_text())
        after, width, height = record.fromUiautomatorXml(dumps[4].read_text())
        self.assertEqual((width, height), (1080, 2340))
        delta = record.difference(before, after)
        self.assertEqual(list(delta), ["change"])
        (only,) = delta["change"].values()
        self.assertEqual(only, {"set": {"text": "khoobam, to?"}})

    def test_replayHtmlIsWritten(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "chat.record"
            writer = None
            for t, dump in enumerate(sorted(EXAMPLES.glob("chatDump*.xml"))):
                tree, width, height = record.fromUiautomatorXml(dump.read_text())
                writer = writer or record.RecordWriter(target, width, height)
                writer.append(tree, t)
            page = record.writeReplayHtml(target).read_text()
            self.assertNotIn("/*RECORD_DATA*/null", page)
            self.assertIn("khoobam", page)
            json.loads((target / "manifest.json").read_text())


if __name__ == "__main__":
    unittest.main()
