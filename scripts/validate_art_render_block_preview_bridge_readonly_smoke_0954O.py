from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path


STAGE_ID = "0954O_ART_RENDER_BLOCK_PREVIEW_BRIDGE_READONLY_SMOKE"
STAGE_TYPE = "art_render_block_preview_bridge_readonly_smoke_only"
PASS_STATUS = "ART_RENDER_BLOCK_PREVIEW_BRIDGE_READONLY_SMOKE_PASS"
NEXT_STAGE = "0954P_ART_RENDER_BLOCK_PREVIEW_BRIDGE_READONLY_SEAL"
PY_OK = "ALL_0954O_ART_RENDER_BLOCK_PREVIEW_BRIDGE_READONLY_SMOKE_CHECKS_OK"
PACKAGE_MANIFEST = "docs/audit_packages/art_render_block_preview_bridge_readonly_smoke_0954O_manifest.json"
ZIP_PATH = "docs/audit_packages/art_render_block_preview_bridge_readonly_smoke_0954O.zip"
CANDIDATE_PATH = "frontend/workbench/preview_bridge_candidates/art_render_blocks_readonly_preview_candidate_0954N.json"

REQUIRED_FILES = [
    "docs/audit/art_render_block_preview_bridge_readonly_smoke_0954O_report.md",
    "docs/audit/art_render_block_preview_bridge_readonly_smoke_0954O_result.json",
    "docs/audit/art_render_block_preview_bridge_readonly_smoke_0954O_checklist.json",
    "scripts/validate_art_render_block_preview_bridge_readonly_smoke_0954O.py",
    PACKAGE_MANIFEST,
]

SOURCE_FILES = [
    CANDIDATE_PATH,
    "docs/audit/art_render_block_preview_bridge_readonly_apply_0954N_result.json",
    "docs/audit/art_render_block_preview_bridge_readonly_apply_0954N_report.md",
    "docs/audit_packages/art_render_block_preview_bridge_readonly_apply_0954N_manifest.json",
    "docs/foundation/art_render_block_preview_bridge_readonly_apply_contract_0954M.json",
    "docs/audit/art_render_block_preview_bridge_readonly_apply_contract_0954M_result.json",
    "docs/foundation/art_render_block_preview_bridge_apply_contract_or_gate_0954L.json",
    "docs/foundation/art_render_block_preview_bridge_scope_contract_0954K.json",
    "docs/audit/legacy_card_updates_to_art_render_block_inactive_seal_0954J_result.json",
    "compatibility/card_updates/legacy_card_updates_art_render_block_inactive_apply_0954H.json",
    "docs/contracts/workbench_runtime_preview_bridge_069E.schema.json",
    "docs/frontend_experience/workbench_runtime_preview_bridge_069E_report.md",
    "docs/frontend_experience/workbench_preview_viewmodel_contract_071A.md",
    "docs/frontend_experience/workbench_preview_viewmodel_builder_071B.md",
]

MUST_BE_FALSE = [
    "candidate_asset_modified",
    "index_html_modified",
    "frontend_runtime_modified",
    "component_grid_behavior_changed",
    "backend_modified",
    "endpoint_created",
    "runtime_import_allowed",
    "runtime_import_performed",
    "active_render_allowed",
    "active_render_plan_created",
    "provider_called",
    "memory_read",
    "memory_write",
    "feishu_writeback",
    "formal_scoring",
    "formal_export",
    "server_deploy",
    "inactive_actions_made_executable",
]

RUNTIME_FILES_TO_SCAN = [
    "frontend/workbench/index.html",
    "frontend/workbench/workbench_dynamic_cards_v1.js",
    "frontend/workbench/workbench_agent_runtime_client_v1.js",
    "frontend/workbench/workbench_runtime_preview_bridge_069E.js",
    "frontend/workbench/workbench_preview_viewmodel_adapter_070G.js",
    "backend/xiaobei_ai/workbench_preview_viewmodel_builder_071B.py",
    "backend/xiaobei_ai/workbench_preview_viewmodel_routes_071C.py",
]

FORBIDDEN_RUNTIME_REFS = [
    "art_render_blocks_readonly_preview_candidate_0954N",
    "art_render_block_preview_bridge_readonly_smoke_0954O",
    "validate_art_render_block_preview_bridge_readonly_smoke_0954O",
]

FORBIDDEN_ZIP_PATTERNS = [
    re.compile(r"(^|/)\.env($|[./_-])", re.IGNORECASE),
    re.compile(r"token", re.IGNORECASE),
    re.compile(r"secret", re.IGNORECASE),
    re.compile(r"student[_-]?private", re.IGNORECASE),
    re.compile(r"真实学生数据"),
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=None)
    return parser.parse_args()


def get_root() -> Path:
    args = parse_args()
    if args.root:
        return Path(args.root).resolve()
    return Path(__file__).resolve().parents[1]


ROOT = get_root()


def read_json(relative_path: str) -> dict:
    with (ROOT / relative_path).open("r", encoding="utf-8") as handle:
        value = json.load(handle)
    if not isinstance(value, dict):
        raise AssertionError(f"{relative_path} must contain a JSON object")
    return value


def normalize_newlines(data: bytes) -> bytes:
    return data.replace(b"\r\n", b"\n").replace(b"\r", b"\n")


def bytes_match_manifest(path: Path, expected_sha: str, expected_size: int) -> bool:
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() == expected_sha and len(data) == expected_size:
        return True
    return hashlib.sha256(normalize_newlines(data)).hexdigest() == expected_sha


def assert_files_exist() -> None:
    for relative_path in [*REQUIRED_FILES, *SOURCE_FILES]:
        if not (ROOT / relative_path).is_file():
            raise AssertionError(f"missing file: {relative_path}")
    if not (ROOT / ZIP_PATH).is_file():
        raise AssertionError(f"missing zip: {ZIP_PATH}")


def assert_result() -> None:
    result = read_json("docs/audit/art_render_block_preview_bridge_readonly_smoke_0954O_result.json")
    if result.get("stage_id") != STAGE_ID:
        raise AssertionError("result stage_id mismatch")
    if result.get("stage_type") != STAGE_TYPE:
        raise AssertionError("result stage_type mismatch")
    if result.get("previous_stage") != "0954N_ART_RENDER_BLOCK_PREVIEW_BRIDGE_READONLY_APPLY":
        raise AssertionError("result previous_stage mismatch")
    if result.get("previous_status") != "ART_RENDER_BLOCK_PREVIEW_BRIDGE_READONLY_APPLY_PASS":
        raise AssertionError("result previous_status mismatch")
    for key in [
        "candidate_asset_loaded",
        "preview_candidate_asset_verified",
        "inactive_art_render_plan_reference_verified",
        "readonly_preview_candidate",
        "teacher_review_required",
        "all_actions_inert_verified",
    ]:
        if result.get(key) is not True:
            raise AssertionError(f"result {key} must be true")
    for key in MUST_BE_FALSE:
        if result.get(key) is not False:
            raise AssertionError(f"result {key} must be false")
    if result.get("runtime_connected") is not False:
        raise AssertionError("result runtime_connected must be false")
    if result.get("legacy_card_block_count_verified") != 12:
        raise AssertionError("legacy count mismatch")
    if result.get("candidate_patch_block_count_verified") != 1:
        raise AssertionError("candidate patch count mismatch")
    if result.get("review_gate_block_count_verified") != 1:
        raise AssertionError("review gate count mismatch")
    if result.get("status_summary_block_count_verified") != 1:
        raise AssertionError("status summary count mismatch")
    if result.get("action_count") != 100:
        raise AssertionError("action_count mismatch")
    if result.get("action_issues") != []:
        raise AssertionError("action_issues must be empty")
    if result.get("final_status") != PASS_STATUS:
        raise AssertionError("final_status mismatch")
    if result.get("recommended_next_stage") != NEXT_STAGE:
        raise AssertionError("recommended_next_stage mismatch")


def assert_previous_chain() -> None:
    n = read_json("docs/audit/art_render_block_preview_bridge_readonly_apply_0954N_result.json")
    m = read_json("docs/foundation/art_render_block_preview_bridge_readonly_apply_contract_0954M.json")
    j = read_json("docs/audit/legacy_card_updates_to_art_render_block_inactive_seal_0954J_result.json")
    if n.get("final_status") != "ART_RENDER_BLOCK_PREVIEW_BRIDGE_READONLY_APPLY_PASS":
        raise AssertionError("0954N final_status mismatch")
    if n.get("preview_candidate_asset_created") is not True:
        raise AssertionError("0954N preview candidate mismatch")
    if m.get("final_status") != "ART_RENDER_BLOCK_PREVIEW_BRIDGE_READONLY_APPLY_CONTRACT_PASS":
        raise AssertionError("0954M final_status mismatch")
    if j.get("final_status") != "LEGACY_CARD_UPDATES_ART_RENDER_BLOCK_INACTIVE_SEALED":
        raise AssertionError("0954J seal mismatch")


def iter_candidate_blocks(candidate: dict) -> list[dict]:
    blocks = candidate.get("blocks") or {}
    legacy = list(blocks.get("legacy_card_blocks") or [])
    return [
        *legacy,
        blocks.get("candidate_patch_block") or {},
        blocks.get("review_gate_block") or {},
        blocks.get("status_summary_block") or {},
    ]


def assert_candidate_asset() -> None:
    candidate = read_json(CANDIDATE_PATH)
    if candidate.get("stage_id") != "0954N_ART_RENDER_BLOCK_PREVIEW_BRIDGE_READONLY_APPLY":
        raise AssertionError("candidate stage_id mismatch")
    if candidate.get("readonly_preview_candidate") is not True:
        raise AssertionError("candidate readonly_preview_candidate mismatch")
    if candidate.get("teacher_review_required") is not True:
        raise AssertionError("candidate teacher_review_required mismatch")
    if candidate.get("runtime_connected") is not False:
        raise AssertionError("candidate runtime_connected must be false")
    for key in [
        "provider_called",
        "memory_read",
        "memory_write",
        "feishu_writeback",
        "formal_scoring",
        "formal_export",
        "server_deploy",
        "runtime_import_performed",
        "active_render_plan_created",
        "inactive_actions_made_executable",
    ]:
        if candidate.get(key) is not False:
            raise AssertionError(f"candidate {key} must be false")
    plan = candidate.get("inactive_art_render_plan") or {}
    if plan.get("plan_id") != "inactive_art_render_plan_0954H_qinglv_legacy_compat":
        raise AssertionError("inactive art render plan mismatch")
    counts = candidate.get("block_counts") or {}
    if counts != {
        "legacy_card_block": 12,
        "candidate_patch_block": 1,
        "review_gate_block": 1,
        "status_summary_block": 1,
    }:
        raise AssertionError(f"candidate block_counts mismatch: {counts}")
    blocks = candidate.get("blocks") or {}
    if len(blocks.get("legacy_card_blocks") or []) != 12:
        raise AssertionError("legacy block list length mismatch")
    issues = []
    action_count = 0
    for block in iter_candidate_blocks(candidate):
        if not block:
            raise AssertionError("missing block in candidate")
        for action in block.get("actions") or []:
            action_count += 1
            if action.get("enabled") is not False or action.get("executes_runtime") is not False:
                issues.append({"block_id": block.get("block_id"), "action": action})
    if action_count != 100:
        raise AssertionError(f"action_count mismatch: {action_count}")
    if issues:
        raise AssertionError(f"action issues found: {issues}")


def assert_static_preview_refs() -> None:
    schema = read_json("docs/contracts/workbench_runtime_preview_bridge_069E.schema.json")
    if schema.get("title") != "069E Workbench Runtime Preview Bridge":
        raise AssertionError("069E schema title mismatch")
    for relative_path, phrase in [
        ("docs/frontend_experience/workbench_runtime_preview_bridge_069E_report.md", "runtime_attached"),
        ("docs/frontend_experience/workbench_preview_viewmodel_contract_071A.md", "Workbench Preview ViewModel"),
        ("docs/frontend_experience/workbench_preview_viewmodel_builder_071B.md", "纯函数"),
    ]:
        if phrase not in (ROOT / relative_path).read_text(encoding="utf-8", errors="ignore"):
            raise AssertionError(f"{relative_path} missing {phrase}")


def run_static_checks() -> None:
    subprocess.run([sys.executable, "-m", "py_compile", str(ROOT / "scripts/validate_art_render_block_preview_bridge_readonly_smoke_0954O.py")], check=True, cwd=ROOT)


def assert_runtime_not_imported() -> None:
    for relative_path in RUNTIME_FILES_TO_SCAN:
        path = ROOT / relative_path
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for ref in FORBIDDEN_RUNTIME_REFS:
            if ref in text:
                raise AssertionError(f"runtime file references readonly smoke/candidate: {relative_path} -> {ref}")


def assert_report() -> None:
    report = (ROOT / "docs/audit/art_render_block_preview_bridge_readonly_smoke_0954O_report.md").read_text(encoding="utf-8")
    for phrase in [
        "candidate_asset_loaded=true",
        "legacy_card_block=12",
        "action_count=100",
        "action_issues=[]",
        "runtime_connected=false",
        "enabled=false",
        "executes_runtime=false",
        "ZIP_ENTRY_COUNT=",
        PY_OK,
    ]:
        if phrase not in report:
            raise AssertionError(f"report missing phrase: {phrase}")


def assert_zip_path_safe(name: str) -> None:
    if "\\" in name:
        raise AssertionError(f"zip path must use forward slashes: {name}")
    if name.startswith("/") or re.match(r"^[A-Za-z]:", name):
        raise AssertionError(f"zip path must be relative: {name}")
    parts = name.split("/")
    if ".." in parts or any(part == "" for part in parts):
        raise AssertionError(f"zip path must not contain empty or parent segments: {name}")
    for pattern in FORBIDDEN_ZIP_PATTERNS:
        if pattern.search(name):
            raise AssertionError(f"zip contains forbidden path pattern: {name}")


def assert_zip_manifest(expected_files: list[str]) -> None:
    manifest = read_json(PACKAGE_MANIFEST)
    if manifest.get("stage_id") != STAGE_ID:
        raise AssertionError("package manifest stage_id mismatch")
    if manifest.get("package_type") != "github_review_audit_package":
        raise AssertionError("package_type mismatch")
    files = manifest.get("files")
    if not isinstance(files, list):
        raise AssertionError("manifest files must be list")
    manifest_paths = {item.get("path") for item in files}
    expected_paths = set(expected_files)
    if manifest_paths != expected_paths:
        raise AssertionError(f"manifest paths mismatch: {sorted(manifest_paths ^ expected_paths)}")
    entries = {}
    for item in files:
        path = item.get("path")
        assert_zip_path_safe(path)
        entries[path] = item
        if path == PACKAGE_MANIFEST and item.get("sha256") == "SELF_REFERENTIAL_MANIFEST":
            continue
        if not bytes_match_manifest(ROOT / path, item.get("sha256"), item.get("size_bytes")):
            raise AssertionError(f"manifest sha256 mismatch: {path}")
    with zipfile.ZipFile(ROOT / ZIP_PATH, "r") as archive:
        names = set(archive.namelist())
        for name in names:
            assert_zip_path_safe(name)
        if names != manifest_paths:
            raise AssertionError(f"zip/manifest path mismatch: {sorted(names ^ manifest_paths)}")
        for name in names:
            entry = entries[name]
            data = archive.read(name)
            if name == PACKAGE_MANIFEST and entry.get("sha256") == "SELF_REFERENTIAL_MANIFEST":
                continue
            if entry.get("sha256") != hashlib.sha256(data).hexdigest():
                raise AssertionError(f"zip sha256 mismatch: {name}")
            if entry.get("size_bytes") != len(data):
                raise AssertionError(f"zip size mismatch: {name}")
    if manifest.get("zip_self_entry_count") != len(expected_paths):
        raise AssertionError("zip_self_entry_count mismatch")


def main() -> int:
    try:
        assert_files_exist()
        assert_result()
        assert_previous_chain()
        assert_candidate_asset()
        assert_static_preview_refs()
        run_static_checks()
        assert_runtime_not_imported()
        assert_report()
        assert_zip_manifest([*REQUIRED_FILES, *SOURCE_FILES])
    except Exception as exc:
        print(f"0954O_VALIDATION_FAILED: {exc}", file=sys.stderr)
        return 1
    print(PY_OK)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
