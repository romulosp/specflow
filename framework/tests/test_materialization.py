import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from specflow.consumer import initialize, new_change
from specflow.fileops import Transaction
from specflow.materialization import materialize
from specflow.memory import load
from specflow.workflow import assess
from specflow.storage import Fault, digest, read_json


class MaterializationTests(TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        initialize(self.root)
        draft = new_change(self.root, "Recuperar uma revisão")
        self.change_id = draft["changeId"]
        self.folder = self.root / draft["path"]
        self.draft = read_json(self.folder / "draft.json")

    def write(self, ref, value):
        file = self.root / ref
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(json.dumps(value).encode("utf-8"))
        return {"path": ref, "role": "input", "digestProfile": "sha256-bytes-v1",
                "sha256": digest(file.read_bytes())}

    def request(self, attempt="initial", previous=None):
        base = self.folder.relative_to(self.root).as_posix()
        suffix = "" if attempt == "initial" else "-" + attempt
        review = base + "/reviews/spec/review-r1" + suffix
        matrix = base + ("/traceability" if not suffix else "/traceability-r1" + suffix)
        manifest = []
        for role in ("proposal", "spec", "design", "tasks"):
            ref = self.draft["documentRefs"][role]
            manifest.append({"path": ref, "role": role, "digestProfile": "sha256-utf8-lf-v1",
                             "sha256": digest((self.root / ref).read_bytes(), "sha256-utf8-lf-v1")})
        artifacts = [self.write(review + ".json", {"schemaVersion": 1, "kind": "spec", "id": "review",
                      "reviewer": "fixture", "findings": [], "targetManifest": manifest}),
                     self.write(matrix + ".json", {"schemaVersion": 1, "items": [{
                         "requirementId": "RF-01", "acceptanceId": "CA-01", "taskIds": ["T1"],
                         "artifactRefs": [manifest[1]["path"]], "evidenceIds": [], "requiredMethod": "functional"}]}),
                     self.write(review + "-detail.json", {}),
                     self.write(review + "-receipt.json", {"threadId": "thread", "turnId": "review",
                                "model": "fixture", "effort": "low"}),
                     self.write(base + "/traceability-r1" + suffix + "-receipt.json",
                                {"threadId": "thread", "turnId": "matrix", "model": "fixture", "effort": "low"})]
        ref = review + "-materialization.json"
        self.write(ref, {"schemaVersion": 1, "changeId": self.change_id, "revision": "r1", "attempt": attempt,
                         "contractManifest": manifest, "reviewRef": review + ".json", "traceabilityRef": matrix + ".json",
                         "artifactManifest": artifacts, "previousChangeSha256": previous})
        return ref

    def test_process_controls_are_bound_to_revision_and_future_evidence(self):
        request = self.request()
        payload = read_json(self.root / request)
        target = payload["contractManifest"]
        source = target[-1]
        ref = payload["traceabilityRef"].replace(".json", "-controls.json")
        controls = {"schemaVersion": 1, "identity": {"mission": "Sprint005", "story": "hu", "revision": "r1"},
                    "targetManifest": target, "sourceSha256": source["sha256"], "links": [
                        {"sourceId": "MX-01", "checkId": "CK-01", "controlId": "PRE-01",
                         "phase": "revisao_spec", "responsibility": "revisor", "requiredMethod": "structural",
                         "artifactRef": source["path"], "status": "planned"}]}
        for status, result in [("approved", False), ("planned", True)]:
            controls["links"][0]["status"] = status
            payload["artifactManifest"] = payload["artifactManifest"][:5] + [self.write(ref, controls)]
            self.write(request, payload)
            if result:
                self.assertFalse(materialize(self.root, self.change_id, request)["reused"])
            else:
                with self.assertRaisesRegex(Fault, "MATERIALIZATION_CONTROLS_INVALID"):
                    materialize(self.root, self.change_id, request)

    def test_clause_controls_require_literal_text_in_the_manifest_document(self):
        doc = self.draft["documentRefs"]["proposal"]
        excerpt = "A revisão deve preceder a decisão registrada."
        (self.root / doc).write_bytes(("\ufeff" + excerpt + "\r\n").encode("utf-8"))
        request = self.request()
        payload = read_json(self.root / request)
        target = payload["contractManifest"]
        ref = payload["traceabilityRef"].replace(".json", "-controls.json")
        link = {"sourceId": "MX-01", "checkId": "CK-01", "controlId": "PRE-01",
                "phase": "revisao_spec", "responsibility": "Marcos", "requiredMethod": "structural",
                "artifactRef": doc, "status": "planned", "taskIds": ["T1"],
                "clause": {"category": "spec_review", "line": 1, "excerpt": excerpt + " Alterado."}}
        controls = {"schemaVersion": 1, "identity": {"mission": "Sprint006", "story": "hu", "revision": "r1"},
                    "targetManifest": target, "sourceSha256": target[-1]["sha256"], "links": [link]}
        payload["artifactManifest"].append(self.write(ref, controls))
        self.write(request, payload)
        with self.assertRaisesRegex(Fault, "MATERIALIZATION_CLAUSE_INVALID"):
            materialize(self.root, self.change_id, request)
        link["clause"]["excerpt"] = excerpt
        payload["artifactManifest"][-1] = self.write(ref, controls)
        self.write(request, payload)
        self.assertEqual(materialize(self.root, self.change_id, request)["observedState"], "EM_REVISAO_SPEC")

    def test_clean_contract_uses_installed_policy_and_gate_checks_the_record(self):
        request = self.request()
        payload = read_json(self.root / request)
        self.write(request, {**payload, "processPolicy": True})
        materialized = materialize(self.root, self.change_id, request)
        state = read_json(self.root / materialized["changeRef"])
        ref = state["processPolicyRef"]
        record = read_json(self.root / ref)
        self.assertEqual(record["targetManifest"], payload["contractManifest"])
        self.assertEqual(record["coverageFloor"], 80)
        self.assertTrue(materialize(self.root, self.change_id, request)["reused"])
        with self.assertRaisesRegex(Fault, "HUMAN_DECISION_MISSING"):
            assess(load(self.root, self.change_id), "SPEC_APROVADA")
        self.write(ref, {**record, "coverageFloor": 1})
        with self.assertRaisesRegex(Fault, "PROCESS_POLICY_DIVERGED"):
            assess(load(self.root, self.change_id), "SPEC_APROVADA")
        (self.root / ref).unlink()
        with self.assertRaisesRegex(Fault, "PROCESS_POLICY_MISSING"):
            assess(load(self.root, self.change_id), "SPEC_APROVADA")

    def test_materialization_preserves_draft_and_reuses_record(self):
        request = self.request()
        record = materialize(self.root, self.change_id, request)
        self.assertFalse(record["reused"])
        self.assertFalse((self.folder / "draft.json").exists())
        self.assertEqual(read_json(self.folder / "materialization-draft.json"), self.draft)
        self.assertEqual(read_json(self.root / record["changeRef"])["decisionRefs"], [])
        self.assertTrue(materialize(self.root, self.change_id, request)["reused"])

    def test_recovers_interruption_after_archiving_draft(self):
        request = self.request()
        with patch.object(Transaction, "_replace", side_effect=OSError("interrupted")):
            with self.assertRaises(OSError):
                materialize(self.root, self.change_id, request)
        self.assertFalse((self.folder / "change.json").exists())
        self.assertEqual(read_json(self.folder / "materialization-draft.json"), self.draft)
        self.assertEqual(materialize(self.root, self.change_id, request)["observedState"], "EM_REVISAO_SPEC")

    def test_refuses_missing_and_stale_artifacts(self):
        request = self.request()
        path = self.folder / "traceability.json"
        previous = path.read_bytes()
        path.unlink()
        with self.assertRaisesRegex(Fault, "ARTIFACT_MISSING"):
            materialize(self.root, self.change_id, request)
        path.write_bytes(previous + b" ")
        with self.assertRaisesRegex(Fault, "ARTIFACT_STALE"):
            materialize(self.root, self.change_id, request)
        self.assertTrue((self.folder / "draft.json").exists())

    def test_new_attempt_replaces_references_and_preserves_old_artifacts(self):
        request = self.request()
        materialize(self.root, self.change_id, request)
        active = self.folder / "change.json"
        prior = active.read_bytes()
        conflict = self.request("bad", "0" * 64)
        with self.assertRaisesRegex(Fault, "MATERIALIZATION_CHANGE_CONFLICT"):
            materialize(self.root, self.change_id, conflict)
        self.assertEqual(active.read_bytes(), prior)
        new_attempt = self.request("second", digest(prior))
        materialize(self.root, self.change_id, new_attempt)
        self.assertTrue((self.folder / "traceability.json").exists())
        self.assertTrue(read_json(active)["traceabilityRef"].endswith("traceability-r1-second.json"))
