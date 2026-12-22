"""Offline tests. No real recordings, weights or network required."""

import asyncio
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, Mock, patch

import engine
import recognizers
import server


class ModelTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.enterContext(patch.object(server, "DATA", self.folder))
        self.enterContext(patch.object(server, "meetings", {}))

    def test_detection_requires_complete_files(self):
        with patch.object(recognizers, "V6", self.folder), patch.object(
            recognizers, "V4", self.folder
        ), patch.object(recognizers, "find_spec", return_value=True):
            self.assertEqual(server.models(), ["base"])
            for name in recognizers.V6_FILES:
                (self.folder / name).touch()
            self.assertEqual(server.models(), ["v6", "base"])
            with self.assertRaises(ValueError):
                recognizers.verify(self.folder, recognizers.V6_FILES)
            with patch.object(recognizers, "find_spec", return_value=None):
                self.assertEqual(server.models(), ["base"])

    def test_creation_and_restore(self):
        def create(**fields):
            return asyncio.run(server.create(Mock(json=AsyncMock(return_value=fields))))

        with patch.object(server, "models", return_value=["v6", "v4", "base"]):
            new = create()
            self.assertEqual(new["model"], "v6")
            old = create(model="v4")
            self.assertEqual(old["model"], "v4")
            with self.assertRaises(server.HTTPException) as error:
                create(model="../unknown")
            self.assertEqual(error.exception.status_code, 400)
        del old["model"]
        path = self.folder / old["id"] / "meeting.json"
        path.write_text(json.dumps(old), encoding="utf8")
        server.meetings.clear()
        server.restore()
        self.assertEqual(server.get(old["id"])["model"], "base")
        self.assertEqual(server.get(new["id"])["model"], "v6")

    def test_queue_switches_only_when_needed(self):
        choices = ["v6", "v6", "v4", "v6"]
        for i, choice in enumerate(choices):
            server.meetings[i] = {"model": choice}
        jobs = Mock()
        jobs.get.side_effect = [0, 1, 2, 3, StopIteration]
        with patch.object(server, "jobs", jobs), patch.object(
            engine, "load", side_effect=lambda name: name
        ) as load, patch.object(engine, "release"), patch.object(server, "process") as process:
            with self.assertRaises(StopIteration):
                server.worker()
        self.assertEqual([c.args[0] for c in load.call_args_list], ["v6", "v4", "v6"])
        self.assertEqual([c.args[2] for c in process.call_args_list], choices)

    def test_bpe_time_bounds_and_review(self):
        words = recognizers.word_spans(
            [(0, "▁", .9), (1, "kh", .8), (1, "ông", .6),
             (1, "▁mở", .9), (5, "<unk>", .8)], .43, .08
        )
        self.assertEqual([w[2] for w in words], ["không", "mở", "[chưa rõ]"])
        self.assertEqual([w[3] for w in words], [.6, .9, 0])
        self.assertTrue(all(0 <= a < b <= .43 for a, b, *_ in words))
        self.assertEqual(recognizers.word_spans([], .2, .08), [])


if __name__ == "__main__":
    unittest.main()
