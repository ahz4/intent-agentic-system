from __future__ import annotations
import argparse, json, hashlib, os, sys, tempfile
from collections import deque
from datetime import datetime, timezone
from pathlib import Path

CORE_DIRS = ["graph", "instructions", "workflows", "decisions", "history", "logs", "evaluations", "risks"]
CORE_FILES = ["STRUCTURE.md", "intent-config.json"]
RELATIONSHIPS = {
    "contains": {"direction": "outgoing", "propagate": False},
    "implements": {"direction": "outgoing", "propagate": True},
    "depends_on": {"direction": "outgoing", "propagate": True},
    "uses": {"direction": "outgoing", "propagate": True},
    "reads_from": {"direction": "outgoing", "propagate": True},
    "writes_to": {"direction": "outgoing", "propagate": True},
    "displays": {"direction": "outgoing", "propagate": True},
    "constrains": {"direction": "outgoing", "propagate": True},
    "tested_by": {"direction": "outgoing", "propagate": True},
    "documented_by": {"direction": "outgoing", "propagate": True},
    "calls": {"direction": "outgoing", "propagate": True},
    "configured_by": {"direction": "outgoing", "propagate": True},
}
VALID_NODE_STATUSES = {"active", "proposed", "deprecated", "removed"}
VALID_REL_STATUSES = {"proposed", "verified", "uncertain", "stale", "rejected"}


def now():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def json_dump(path: Path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _same_file_state(path: Path, expected):
    try:
        current = path.lstat()
    except FileNotFoundError:
        return False
    return (
        current.st_dev,
        current.st_ino,
        current.st_size,
        current.st_mtime_ns,
        current.st_ctime_ns,
    ) == (
        expected.st_dev,
        expected.st_ino,
        expected.st_size,
        expected.st_mtime_ns,
        expected.st_ctime_ns,
    )


def _same_directory(path: Path, expected):
    try:
        current = path.lstat()
    except FileNotFoundError:
        return False
    return (
        current.st_dev == expected.st_dev
        and current.st_ino == expected.st_ino
        and path.is_dir()
        and not path.is_symlink()
    )


def _rollback_init(intent, intent_state, created_dirs, created_files):
    errors = []
    for path, state in reversed(created_files):
        try:
            if _same_file_state(path, state):
                path.unlink()
            elif path.exists() or path.is_symlink():
                errors.append(f"{path} changed and was not removed")
        except OSError as error:
            errors.append(f"could not remove {path}: {error}")
    for path, state in reversed(created_dirs):
        try:
            if _same_directory(path, state):
                path.rmdir()
            elif path.exists() or path.is_symlink():
                errors.append(f"{path} changed and was not removed")
        except OSError as error:
            errors.append(f"could not remove {path}: {error}")
    if intent_state is not None:
        try:
            if _same_directory(intent, intent_state):
                intent.rmdir()
            elif intent.exists() or intent.is_symlink():
                errors.append(f"{intent} changed and was not removed")
        except OSError as error:
            errors.append(f"could not remove {intent}: {error}")
    return errors


def _stage_init_files(staged, root):
    structure = """# INTENT project map\n\nThis file is the stable entry point for an INTENT-enabled project.\n\n- `intent-config.json`: core/schema version and project settings.\n- `graph/graph.json`: project nodes and typed relationships.\n- `graph/schema.json`: graph contract.\n- `instructions/`: project-specific instructions; must not override INTENT core invariants.\n- `workflows/`: project workflows.\n- `decisions/`: creator-approved decisions.\n- `history/`: append-only change and migration records.\n- `logs/`: operational logs; never store secrets.\n- `evaluations/`: test scenarios and results.\n- `risks/`: identified risks and mitigations.\n\nApplication folders remain project-specific. Map their concepts and paths in the graph; do not force the application into a universal layout.\n\n## Protected core rules\n\nDo not rename or delete core folders, change the graph contract, or reinterpret relationship types without a versioned migration and creator approval. Put project-specific additions in approved extension areas.\n"""
    (staged / "STRUCTURE.md").write_text(structure, encoding="utf-8")
    config = {"intent_core_version": "0.1.0", "graph_schema_version": "1.0.0", "project_id": root.name or "project", "created_at": now(), "extensions": [], "policy": {"safe_mode_default": True, "require_approval_for_core_changes": True, "require_approval_for_destructive_changes": True}}
    json_dump(staged / "intent-config.json", config)
    schema = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$id": "https://intent-framework.org/schemas/graph-1.0.0.json",
        "title": "INTENT Project Graph",
        "description": "Portable graph contract for INTENT Core 1.0.0",
        "type": "object",
        "required": ["schema_version", "metadata", "nodes", "relationships"],
        "properties": {
            "schema_version": {"const": "1.0.0"},
            "metadata": {"type": "object"},
            "nodes": {"type": "array", "items": {"type": "object", "required": ["id", "type", "label", "status"], "properties": {
                "id": {"type": "string", "minLength": 1}, "type": {"type": "string", "minLength": 1}, "label": {"type": "string", "minLength": 1},
                "status": {"enum": sorted(VALID_NODE_STATUSES)}, "paths": {"type": "array", "items": {"type": "string"}}, "description": {"type": "string"}, "tags": {"type": "array", "items": {"type": "string"}}, "provenance": {"type": "array"}
            }}},
            "relationships": {"type": "array", "items": {"type": "object", "required": ["id", "from", "to", "type", "status"], "properties": {
                "id": {"type": "string", "minLength": 1}, "from": {"type": "string", "minLength": 1}, "to": {"type": "string", "minLength": 1},
                "type": {"type": "string", "minLength": 1}, "status": {"enum": sorted(VALID_REL_STATUSES)}, "evidence": {"type": "array", "items": {"type": "object"}}, "confidence": {"type": "number", "minimum": 0, "maximum": 1}
            }}}
        },
        "x-intent": {"schema_version": "1.0.0", "required_node_fields": ["id", "type", "label", "status"], "required_relationship_fields": ["id", "from", "to", "type", "status"], "node_statuses": sorted(VALID_NODE_STATUSES), "relationship_statuses": sorted(VALID_REL_STATUSES), "relationship_types": RELATIONSHIPS, "evidence_required_for_verified": True, "path_base": "project_root"}
    }
    json_dump(staged / "graph" / "schema.json", schema)
    graph = {"schema_version": "1.0.0", "metadata": {"project_id": config["project_id"], "created_at": now(), "updated_at": now()}, "nodes": [], "relationships": []}
    json_dump(staged / "graph" / "graph.json", graph)


def init_project(root: Path):
    root = root.resolve()
    intent = root / "INTENT"
    root.mkdir(parents=True, exist_ok=True)
    try:
        intent.lstat()
    except FileNotFoundError:
        pass
    else:
        if intent.is_symlink():
            raise ValueError(f"{intent} is a symlink; refusing to initialize")
        if not intent.is_dir():
            raise ValueError(f"{intent} already exists and is not a directory; refusing to initialize")
        raise ValueError(f"{intent} already exists; refusing to overwrite or modify it")

    with tempfile.TemporaryDirectory(dir=root, prefix=".intent-init-") as temporary:
        staged = Path(temporary) / "INTENT"
        staged.mkdir()
        for d in CORE_DIRS:
            (staged / d).mkdir()
        _stage_init_files(staged, root)

        intent_state = None
        created_dirs = []
        created_files = []
        try:
            intent.mkdir()
            intent_state = intent.lstat()
            for d in CORE_DIRS:
                destination = intent / d
                destination.mkdir()
                created_dirs.append((destination, destination.lstat()))
            for relative in (
                Path("STRUCTURE.md"),
                Path("intent-config.json"),
                Path("graph/schema.json"),
                Path("graph/graph.json"),
            ):
                destination = intent / relative
                os.link(staged / relative, destination)
                created_files.append((destination, destination.lstat()))
        except BaseException as error:
            cleanup_errors = _rollback_init(intent, intent_state, created_dirs, created_files)
            if cleanup_errors:
                details = "; ".join(cleanup_errors)
                raise RuntimeError(
                    f"Initialization failed; partial output could not be fully removed: {details}"
                ) from error
            raise
    return intent


def load_graph(root: Path):
    p = root / "INTENT" / "graph" / "graph.json"
    if not p.exists(): raise FileNotFoundError(f"Graph not found: {p}")
    return json.loads(p.read_text(encoding="utf-8"))


def validate(root: Path):
    intent = root / "INTENT"
    errors, warnings = [], []
    for f in CORE_FILES:
        if not (intent / f).is_file(): errors.append(f"Missing required file: INTENT/{f}")
    for d in CORE_DIRS:
        if not (intent / d).is_dir(): errors.append(f"Missing required directory: INTENT/{d}")
    try:
        config = json.loads((intent / "intent-config.json").read_text(encoding="utf-8"))
        graph = load_graph(root)
        schema = json.loads((intent / "graph" / "schema.json").read_text(encoding="utf-8"))
    except Exception as e:
        errors.append(f"Cannot load required JSON: {e}")
        return errors, warnings
    if config.get("intent_core_version") != "0.1.0": warnings.append("Core version differs from this validator; compatibility is not guaranteed.")
    contract = schema.get("x-intent", {})
    for field in ["schema_version", "metadata", "nodes", "relationships"]:
        if field not in graph:
            errors.append(f"graph: missing required top-level field '{field}'")
    if not isinstance(graph.get("metadata", {}), dict): errors.append("graph: metadata must be an object")
    if not isinstance(graph.get("nodes", []), list): errors.append("graph: nodes must be an array")
    if not isinstance(graph.get("relationships", []), list): errors.append("graph: relationships must be an array")
    if errors: return errors, warnings
    node_ids = set()
    for i, n in enumerate(graph.get("nodes", [])):
        where = f"nodes[{i}]"
        for field in contract.get("required_node_fields", ["id", "type", "label", "status"]):
            if not n.get(field): errors.append(f"{where}: missing required field '{field}'")
        nid = n.get("id")
        if nid in node_ids: errors.append(f"{where}: duplicate node id '{nid}'")
        if nid: node_ids.add(nid)
        if n.get("status") not in VALID_NODE_STATUSES: errors.append(f"{where}: invalid status '{n.get('status')}'")
        for p in n.get("paths", []):
            target = (root / p).resolve()
            if root.resolve() not in target.parents and target != root.resolve(): errors.append(f"{where}: path escapes project root: {p}")
            elif not target.exists(): warnings.append(f"{where}: mapped path does not currently exist: {p}")
    rel_ids = set()
    for i, e in enumerate(graph.get("relationships", [])):
        where = f"relationships[{i}]"
        for field in contract.get("required_relationship_fields", ["id", "from", "to", "type", "status"]):
            if not e.get(field): errors.append(f"{where}: missing required field '{field}'")
        eid = e.get("id")
        if eid in rel_ids: errors.append(f"{where}: duplicate relationship id '{eid}'")
        if eid: rel_ids.add(eid)
        if e.get("from") not in node_ids: errors.append(f"{where}: unknown source node '{e.get('from')}'")
        if e.get("to") not in node_ids: errors.append(f"{where}: unknown target node '{e.get('to')}'")
        if e.get("status") not in VALID_REL_STATUSES: errors.append(f"{where}: invalid status '{e.get('status')}'")
        if e.get("type") not in RELATIONSHIPS: warnings.append(f"{where}: relationship type '{e.get('type')}' is not in core registry; it will not be traversed")
        if e.get("status") == "verified" and not e.get("evidence"): errors.append(f"{where}: verified relationship must include evidence")
        for ev in e.get("evidence", []):
            p = ev.get("path")
            if p:
                target = (root / p).resolve()
                if root.resolve() not in target.parents and target != root.resolve(): errors.append(f"{where}: evidence path escapes project root: {p}")
                elif not target.exists(): warnings.append(f"{where}: evidence path missing: {p}")
    return errors, warnings


def ripple(root: Path, seed: str, max_depth=5, include_unverified=False):
    graph = load_graph(root)
    nodes = {n["id"]: n for n in graph.get("nodes", []) if n.get("id")}
    if seed not in nodes: raise ValueError(f"Unknown seed node: {seed}")
    adjacency = {}
    for e in graph.get("relationships", []):
        spec = RELATIONSHIPS.get(e.get("type"))
        if not spec or not spec["propagate"]: continue
        if e.get("status") == "rejected": continue
        if e.get("status") != "verified" and not include_unverified: continue
        adjacency.setdefault(e["from"], []).append(e)
    queue = deque([(seed, 0, [seed], [])])
    best_depth = {seed: 0}
    impacts = {}
    while queue:
        current, depth, path, rel_path = queue.popleft()
        if depth >= max_depth: continue
        for e in adjacency.get(current, []):
            nxt = e["to"]
            if nxt in path: continue
            nd = depth + 1
            candidate = {"node_id": nxt, "label": nodes.get(nxt, {}).get("label", nxt), "depth": nd, "relationship_path": path + [nxt], "relationship_ids": rel_path + [e["id"]], "evidence": e.get("evidence", []), "relationship_status": e.get("status"), "assessment": "candidate_requires_agent_review"}
            if nxt not in impacts or nd < impacts[nxt]["depth"]: impacts[nxt] = candidate
            if nxt not in best_depth or nd < best_depth[nxt]:
                best_depth[nxt] = nd
                queue.append((nxt, nd, path + [nxt], rel_path + [e["id"]]))
    return {"report_version": "1.0", "intent_core_version": "0.1.0", "generated_at": now(), "seed_node": seed, "max_depth": max_depth, "traversal_policy": "outgoing verified relationships whose core registry entry has propagate=true", "impacts": sorted(impacts.values(), key=lambda x: (x["depth"], x["node_id"])), "limitations": ["Traversal finds graph-connected candidates; it does not prove that a file or feature must change.", "The coordinating agent must inspect current evidence and classify impacts as confirmed, not affected, or unresolved.", "This report does not implement changes or grant approval."]}


def main(argv=None):
    p = argparse.ArgumentParser(prog="intent-core", description="Platform-independent INTENT Core reference tools")
    sub = p.add_subparsers(dest="cmd", required=True)
    pi = sub.add_parser("init"); pi.add_argument("project", nargs="?", default=".")
    pv = sub.add_parser("validate"); pv.add_argument("project", nargs="?", default=".")
    pr = sub.add_parser("ripple"); pr.add_argument("seed"); pr.add_argument("--project", default="."); pr.add_argument("--max-depth", type=int, default=5); pr.add_argument("--include-unverified", action="store_true"); pr.add_argument("--output")
    a = p.parse_args(argv); root = Path(getattr(a, "project", ".")).resolve()
    try:
        if a.cmd == "init":
            dest = init_project(Path(a.project)); print(f"Initialized INTENT Core at {dest}"); return 0
        if a.cmd == "validate":
            errors, warnings = validate(root)
            for w in warnings: print("WARNING:", w)
            for e in errors: print("ERROR:", e)
            if errors: print(f"Validation failed: {len(errors)} error(s), {len(warnings)} warning(s)"); return 1
            print(f"Validation passed: 0 errors, {len(warnings)} warning(s)"); return 0
        if a.cmd == "ripple":
            if a.max_depth < 1: raise ValueError("max-depth must be at least 1")
            report = ripple(root, a.seed, a.max_depth, a.include_unverified)
            out = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
            if a.output: Path(a.output).write_text(out, encoding="utf-8"); print(f"Ripple report written to {a.output}")
            else: print(out)
            return 0
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr); return 2

if __name__ == "__main__": raise SystemExit(main())
