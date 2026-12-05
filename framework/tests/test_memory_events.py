import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from support import CHANGE, make, put
from specflow.memory import load, result
from specflow.memory.events import current_binding, register_event
from specflow.storage import Fault


class EventMemoryTests(unittest.TestCase):
    def test_register_replay_conflict_and_recover_verified_prefix(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            make(root, 1)
            baseline = result(root, CHANGE)
            self.assertNotIn("memory", baseline)
            binding = current_binding(load(root, CHANGE))
            event = {
                "id": "first", "type": "started", "recordedAt": "2026-12-05T00:00:00Z",
                "origin": {"client": "fixture"}, "binding": binding, "sourceRefs": [],
            }
            req = "memory-request.json"
            put(root, req, {"expectedHead": None, "event": event})
            first = register_event(root, CHANGE, req)
            self.assertEqual(first, register_event(root, CHANGE, req))
            self.assertTrue((root / first["handoffRef"]).is_file())
            resumed = result(root, CHANGE)
            self.assertEqual(resumed["memory"]["events"], [first["event"]])
            self.assertEqual(resumed["observedState"], baseline["observedState"])

            put(root, req, {"expectedHead": None, "event": dict(event, id="second")})
            with self.assertRaisesRegex(Fault, "MEMORY_HEAD_CONFLICT"):
                register_event(root, CHANGE, req)
            put(root, req, {"expectedHead": first["checkpoint"]["lastEventSha256"],
                            "event": dict(event, id="second")})
            second = register_event(root, CHANGE, req)
            self.assertEqual(second["event"]["sequence"], 2)
            bad = (root / second["handoffRef"]).parent / "events/000000000002.json"
            bad.write_bytes(b"{")
            recovered = result(root, CHANGE)["memory"]
            self.assertEqual(recovered["events"], [first["event"]])
            self.assertEqual(recovered["diagnostic"], "MEMORY_EVENT_INVALID")
