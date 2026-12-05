"""Portable, append-only event storage for a SpecFlow Change revision."""
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile


def _encode(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False) + "\n").encode()


def _digest(raw):
    return hashlib.sha256(raw).hexdigest()


def _directory(root, change, revision, change_folder=None):
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]*", change):
        raise ValueError("Invalid Change ID")
    if not re.fullmatch(r"r[1-9][0-9]*", revision):
        raise ValueError("Invalid revision")
    root = Path(root).resolve()
    parent = Path(change_folder) if change_folder is not None else root / "specs" / "changes" / change
    folder = parent / "memory" / revision / "events"
    if not folder.resolve().is_relative_to(root):
        raise ValueError("Memory directory escapes workspace")
    return folder


def read_events(root, change, revision, *, change_folder=None):
    """Return the verified prefix and a diagnostic for an inconsistent suffix."""
    folder = _directory(root, change, revision, change_folder)
    events = []
    previous = None
    for path in sorted(folder.glob("[0-9]*.json")):
        try:
            if path.is_symlink():
                raise ValueError("Linked event")
            raw = path.read_bytes()
            event = json.loads(raw)
            if not isinstance(event, dict):
                raise ValueError("Invalid event")
            content = {key: value for key, value in event.items() if key != "eventSha256"}
            if event.get("eventSha256") != _digest(_encode(content)):
                raise ValueError("Invalid event digest")
            if (not isinstance(event.get("binding"), dict) or not isinstance(event.get("id"), str)
                    or not isinstance(event.get("taskProgress", {}), dict)):
                raise ValueError("Invalid event binding")
            expected = len(events) + 1
            if (not isinstance(event, dict) or event.get("schemaVersion") != 1
                    or event.get("changeId") != change or event.get("revision") != revision
                    or event.get("sequence") != expected or path.name != f"{expected:012d}.json"
                    or raw != _encode(event) or event.get("previousEventSha256") != previous):
                raise ValueError("Invalid event")
        except (OSError, UnicodeError, ValueError):
            return events, previous, "MEMORY_EVENT_INVALID"
        events.append(event)
        previous = _digest(raw)
    return events, previous, None


def append_under_lock(root, change, revision, event, expected_head, *, change_folder=None):
    """Append while the caller holds the workspace's native write lock."""
    folder = _directory(root, change, revision, change_folder)
    events, head, issue = read_events(root, change, revision, change_folder=change_folder)
    if issue:
        raise ValueError(issue)
    required = {"id", "type", "recordedAt", "origin", "binding", "sourceRefs"}
    if not isinstance(event, dict) or not required.issubset(event) or not event["id"]:
        raise ValueError("MEMORY_EVENT_INVALID")
    existing = next((item for item in events if item["id"] == event["id"]), None)
    if existing is not None:
        if any(existing.get(key) != value for key, value in event.items()):
            raise ValueError("MEMORY_EVENT_CONFLICT")
        return existing
    if head != expected_head:
        raise ValueError("MEMORY_HEAD_CONFLICT")
    sequence = len(events) + 1
    record = dict(event, schemaVersion=1, changeId=change, revision=revision,
                  sequence=sequence, previousEventSha256=head)
    record["eventSha256"] = _digest(_encode(record))
    folder.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=".event-", dir=folder)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(_encode(record))
            stream.flush()
            os.fsync(stream.fileno())
        os.link(temporary, folder / f"{sequence:012d}.json")
    finally:
        Path(temporary).unlink(missing_ok=True)
    return record



def project_memory(ctx):
    """Rebuild a checkpoint from the active record and committed events."""
    record = ctx["change"] or ctx["draft"]
    change = record["changeId"]
    revision = record["revision"]
    folder = _directory(ctx["root"], change, revision, ctx["folder"])
    if not folder.is_dir():
        return None
    events, head, issue = read_events(ctx["root"], change, revision, change_folder=ctx["folder"])
    binding = current_binding(ctx)
    current = [event for event in events if event["binding"] == binding]
    work = {}
    for event in current:
        work.update(event.get("taskProgress", {}))
    return {
        "schemaVersion": 1,
        "binding": binding,
        "reportedTaskProgress": work,
        "throughSequence": len(events),
        "lastEventSha256": head,
        "diagnostic": issue or ("MEMORY_BINDING_STALE" if events and not current else None),
        "events": current,
    }


def current_binding(ctx):
    record = ctx["change"] or ctx["draft"]
    filename = "change.json" if ctx["change"] else "draft.json"
    path = ctx["folder"] / filename
    if not path.is_file() and ctx["draft"]:
        path = ctx["folder"] / "materialization-draft.json"
    return {
        "projectId": ctx["project"]["projectId"],
        "changeId": record["changeId"],
        "revision": record["revision"],
        "path": path.relative_to(ctx["root"]).as_posix(),
        "sha256": _digest(path.read_bytes()),
    }


def register_event(root, change, request_ref):
    """Bind a proposed event to the checked workspace under the native lock."""
    from . import load, reconciled
    from ..fileops import Transaction
    from ..storage import Fault, read_json, require

    with Transaction(root) as transaction:
        ctx = load(transaction.root, change)
        state = reconciled(ctx)
        request = read_json(transaction.path(request_ref))
        require(isinstance(request, dict) and set(request) == {"expectedHead", "event"},
                "MEMORY_REQUEST_INVALID")
        event = request["event"]
        required = {"id", "type", "recordedAt", "origin", "binding", "sourceRefs"}
        require(isinstance(event, dict) and required <= event.keys()
                and event.keys() <= required | {"taskProgress"}, "MEMORY_EVENT_INVALID")
        work = event.get("taskProgress", {})
        known_tasks = {task for item in ctx.get("trace", {}).get("items", [])
                       for task in item["taskIds"]}
        require(isinstance(work, dict) and work.keys() <= known_tasks
                and all(status in ("pending", "in-progress", "reported-done", "blocked")
                        for status in work.values()), "MEMORY_TASK_PROGRESS_INVALID")
        require(event["type"] in ("started", "progress", "evidence-linked", "blocked", "handoff"),
                "MEMORY_EVENT_INVALID")
        require(all(isinstance(event[key], str) and event[key] for key in ("id", "recordedAt"))
                and isinstance(event["origin"], dict) and isinstance(event["sourceRefs"], list),
                "MEMORY_EVENT_INVALID")
        binding = current_binding(ctx)
        require(event["binding"] == binding, "MEMORY_BINDING_STALE", 1)
        for source in event["sourceRefs"]:
            require(isinstance(source, dict) and set(source) == {"path", "sha256"},
                    "MEMORY_SOURCE_INVALID")
            path = transaction.path(source["path"])
            require(path.is_file() and _digest(path.read_bytes()) == source["sha256"],
                    "MEMORY_SOURCE_STALE", 1)
        try:
            record = append_under_lock(transaction.root, change, binding["revision"],
                                       event, request["expectedHead"], change_folder=ctx["folder"])
        except ValueError as error:
            raise Fault(1, str(error)) from error
        checkpoint = project_memory(ctx)
        ref = (ctx["folder"] / "memory" / binding["revision"] / "handoff.json").relative_to(ctx["root"]).as_posix()
        change_record = ctx["change"] or {}
        handoff = {
            "schemaVersion": 1,
            "checkpoint": checkpoint,
            "observedState": state,
            "requirements": ctx.get("trace", {}).get("items", []),
            "decisionRefs": change_record.get("decisionRefs", []),
            "evidenceRefs": change_record.get("evidenceRefs", []),
            "nextAction": "Reconcile the active Change with the referenced evidence before taking the next permitted action.",
        }
        transaction.apply({ref: _encode(handoff)}, mutable={ref})
        return {"event": record, "checkpoint": checkpoint, "handoffRef": ref}
