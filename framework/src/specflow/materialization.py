"""Publish a checked technical attempt without granting human approval."""
from . import contracts
from .fileops import Transaction
from .memory import read_project
from .policy import process_record
from .storage import digest, dump, fields, read_json, require, text, verify, version


def _read(tx, ref):
    path = tx.path(ref)
    require(path.is_file(), "MATERIALIZATION_INPUT_MISSING", 1)
    require(path.stat().st_nlink == 1 and path.stat().st_size <= 8 * 1024 * 1024,
            "MATERIALIZATION_FILE_INVALID")
    return read_json(path, ref)


def _receipt(tx, ref):
    value = _read(tx, ref)
    fields(value, {"threadId", "turnId", "model", "effort"})
    require(all(text(field) and len(field) <= 300 and "\0" not in field for field in value.values()),
            "MATERIALIZATION_RECEIPT_INVALID")
    return value["threadId"], value["turnId"]


def _controls(tx, ref, revision, manifest):
    value = _read(tx, ref)
    version(value, {"identity", "targetManifest", "sourceSha256", "links"})
    source = next(row for row in manifest if row["role"] == "tasks")
    fields(value["identity"], {"mission", "story", "revision"})
    for key in value["identity"].values():
        contracts.ident(key)
    require(value["identity"]["revision"] == revision and value["targetManifest"] == manifest and
            value["sourceSha256"] == source["sha256"], "MATERIALIZATION_CONTROLS_SCOPE")
    require(isinstance(value["links"], list) and 0 < len(value["links"]) <= 1000, "MATERIALIZATION_CONTROLS_INVALID")
    seen = set()
    for link in value["links"]:
        fields(link, {"sourceId", "checkId", "controlId", "phase", "responsibility",
                      "requiredMethod", "artifactRef", "status"}, {"preparationTaskIds", "clause", "taskIds"})
        key = tuple(link[field] for field in ("sourceId", "checkId", "controlId"))
        for item in key:
            contracts.ident(item)
        expected_phase = "revisao_spec" if key[2].startswith("PRE-") else "validacao"
        artifact_ref = source["path"]
        if "clause" in link:
            phase_by_category = {"spec_review": "revisao_spec", "human_decision": "revisao_spec",
                                 "planning": "planejamento", "tests_coverage": "implementacao",
                                 "implementation_review": "revisao_implementacao", "validation_gate": "validacao",
                                 "human_delivery": "teste_humano", "final_decision": "aceite_final"}
            clause = link["clause"]
            fields(clause, {"category", "line", "excerpt"})
            contracts.enum(clause["category"], phase_by_category)
            expected_phase = phase_by_category[clause["category"]]
            artifact_ref = link["artifactRef"]
            require(artifact_ref in {entry["path"] for entry in manifest}, "MATERIALIZATION_CONTROLS_SCOPE")
            lines = tx.path(artifact_ref).read_text(encoding="utf-8-sig").split("\n")
            line = clause["line"]
            excerpt = clause["excerpt"]
            require(type(line) is int and 1 <= line <= len(lines) and text(excerpt)
                    and 12 <= len(excerpt) <= 1200 and excerpt in lines[line - 1], "MATERIALIZATION_CLAUSE_INVALID")
            contracts.strings(link.get("taskIds", []))
        require(key not in seen and key[0].startswith("MX-") and key[1].startswith("CK-") and
                key[2].startswith(("PRE-", "VAL-")) and link["phase"] == expected_phase and
                link["artifactRef"] == artifact_ref and text(link["responsibility"]) and
                link["status"] == "planned", "MATERIALIZATION_CONTROLS_INVALID")
        contracts.enum(link["requiredMethod"], contracts.METHODS)
        if "preparationTaskIds" in link:
            tasks = contracts.strings(link["preparationTaskIds"])
            require(len(tasks) == len(set(tasks)) and
                    all(task.startswith("T") and task[1:].isdigit() for task in tasks),
                    "MATERIALIZATION_CONTROLS_INVALID")
        seen.add(key)


def materialize(root, change_id, request_ref):
    contracts.ident(change_id)
    with Transaction(root) as tx:
        project = read_project(tx.root)
        base = project["changesPath"] + "/" + change_id + "/"
        require(request_ref.startswith(base + "reviews/spec/"), "MATERIALIZATION_REQUEST_SCOPE")
        request = _read(tx, request_ref)
        version(request, {"changeId", "revision", "attempt", "contractManifest", "reviewRef",
                          "traceabilityRef", "artifactManifest", "previousChangeSha256"}, {"processPolicy"})
        require(request.get("processPolicy", False) in (True, False) and type(request.get("processPolicy", False)) is bool,
                "MATERIALIZATION_POLICY_INVALID")
        require(request["changeId"] == change_id, "CHANGE_ID_MISMATCH")
        revision, attempt = request["revision"], request["attempt"]
        contracts.ident(revision)
        contracts.ident(attempt)
        suffix = "" if attempt == "initial" else "-" + attempt
        review_base = base + "reviews/spec/review-" + revision + suffix
        matrix_base = base + ("traceability" if not suffix else "traceability-" + revision + suffix)
        require(request_ref == review_base + "-materialization.json", "MATERIALIZATION_REQUEST_SCOPE")
        matrix_receipt = base + "traceability-" + revision + suffix + "-receipt.json"
        require(request["reviewRef"] == review_base + ".json" and
                request["traceabilityRef"] == matrix_base + ".json", "MATERIALIZATION_ATTEMPT_SCOPE")
        manifest = request["contractManifest"]
        contracts.manifest(manifest, contract=True)
        for entry in manifest:
            tx.path(entry["path"])
        draft_ref = base + "draft.json"
        archive_ref = base + "materialization-draft.json"
        draft_path, archive_path = tx.path(draft_ref), tx.path(archive_ref)
        draft = contracts.draft(_read(tx, draft_ref if draft_path.exists() else archive_ref))
        require(draft["changeId"] == change_id and draft["revision"] == revision, "DRAFT_SCOPE_MISMATCH")
        require(all(draft["documentRefs"][item["role"]] == item["path"] and item["path"].startswith(base)
                    for item in manifest), "MATERIALIZATION_MANIFEST_SCOPE")
        artifacts = request["artifactManifest"]
        contracts.manifest(artifacts)
        required = {review_base + ".json", review_base + "-detail.json", review_base + "-receipt.json",
                    matrix_base + ".json", matrix_receipt}
        paths = {entry["path"] for entry in artifacts}
        require(paths in (required, required | {matrix_base + "-controls.json"}), "MATERIALIZATION_ARTIFACT_SCOPE")
        for entry in artifacts:
            require(entry["digestProfile"] == "sha256-bytes-v1", "MATERIALIZATION_ARTIFACT_PROFILE")
            tx.path(entry["path"])
        verify(tx.root, manifest + artifacts)
        require(_receipt(tx, review_base + "-receipt.json") != _receipt(tx, matrix_receipt),
                "MATERIALIZATION_SHARED_RECEIPT")
        controls_ref = matrix_base + "-controls.json"
        if controls_ref in paths:
            _controls(tx, controls_ref, revision, manifest)
        review = contracts.review(_read(tx, request["reviewRef"]))
        require(review["kind"] == "spec" and review["targetManifest"] == manifest and
                all(f["source"] == review_base + "-detail.json" for f in review["findings"]),
                "MATERIALIZATION_REVIEW_SCOPE")
        matrix = contracts.traceability(_read(tx, request["traceabilityRef"]))
        documents = {entry["path"] for entry in manifest}
        require(all(not row["evidenceIds"] and set(row["artifactRefs"]) <= documents for row in matrix["items"]),
                "MATERIALIZATION_TRACEABILITY_SCOPE")
        target = base + "change.json"
        current = tx.current(tx.path(target))
        state = contracts.change({"schemaVersion": 1, "changeId": change_id, "revision": revision,
            "claimedState": "EM_REVISAO_SPEC", "contractManifest": manifest, "implementationManifest": [],
            "reviewRefs": [request["reviewRef"]], "traceabilityRef": request["traceabilityRef"],
            **dict.fromkeys(("evidenceRefs", "decisionRefs", "coverageRefs", "securityRefs",
                             "phaseExecutionRefs", "handoffRefs"), [])})
        policy_ref = review_base + "-process-policy.json"
        if request.get("processPolicy"):
            state["processPolicyRef"] = policy_ref
        if current is not None:
            require(not draft_path.exists(), "DRAFT_CHANGE_CONFLICT", 1)
            prior = contracts.change(_read(tx, target))
            if prior == state:
                if request.get("processPolicy"):
                    require(_read(tx, policy_ref) == process_record(state), "PROCESS_POLICY_DIVERGED", 1)
                return {"changeId": change_id, "observedState": state["claimedState"], "changeRef": target, "reused": True}
            require(prior["claimedState"] == "EM_REVISAO_SPEC" and prior["revision"] == revision and
                    prior["changeId"] == change_id and prior["contractManifest"] == manifest and
                    not any(prior[k] for k in ("decisionRefs", "implementationManifest", "evidenceRefs",
                                              "coverageRefs", "securityRefs", "phaseExecutionRefs", "handoffRefs")) and
                    digest(current) == request["previousChangeSha256"], "MATERIALIZATION_CHANGE_CONFLICT", 1)
        else:
            require(request["previousChangeSha256"] is None, "MATERIALIZATION_CHANGE_CONFLICT", 1)
        verify(tx.root, manifest + artifacts)
        if request.get("processPolicy"):
            tx.apply({policy_ref: dump(process_record(state)).encode("utf-8")})
        if draft_path.exists():
            draft_bytes = tx.current(draft_path)
            tx.apply({archive_ref: draft_bytes})
            require(tx.current(draft_path) == draft_bytes, "WRITE_CONCURRENT", 1)
            draft_path.unlink()
        tx._replace(tx.path(target), dump(state).encode("utf-8"), current)
        return {"changeId": change_id, "observedState": state["claimedState"], "changeRef": target, "reused": False}
