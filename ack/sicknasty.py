from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
SUITE_CONFIG_FILE = ROOT / "config.sicknasty.json"
META_CONFIG_FILE = ROOT / "sicknasty-fo4.config.json"

DEFAULT_PROTECTED_ROOTS = (
    Path(r"D:\SICKnasty Suite"),
    Path(r"D:\xEdit 4.1.5q"),
    Path(r"F:\Claude\backup\Private Account Files"),
    Path(r"D:\Claude\_lightbox"),
)


def _read_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def load_suite_config() -> dict[str, Any]:
    raw = _read_json(SUITE_CONFIG_FILE)
    env_map = raw.get("env_overrides") or {}
    for key, env_name in env_map.items():
        if isinstance(env_name, str):
            val = os.environ.get(env_name, "").strip()
            if val:
                raw[key] = val
    return raw


def protected_roots() -> tuple[Path, ...]:
    meta = _read_json(META_CONFIG_FILE)
    items = meta.get("protected_read_only_paths") or []
    roots = list(DEFAULT_PROTECTED_ROOTS)
    seen = {str(p).lower() for p in roots}
    for item in items:
        if isinstance(item, str) and item.strip() and item.lower() not in seen:
            roots.append(Path(item))
            seen.add(item.lower())
    return tuple(roots)


def is_protected_path(target: str | Path) -> bool:
    resolved = Path(target).resolve()
    for root in protected_roots():
        try:
            resolved.relative_to(root.resolve())
            return True
        except ValueError:
            continue
    return False


def assert_writable(target: str | Path) -> Path:
    path = Path(target)
    if is_protected_path(path):
        raise PermissionError(f"Refusing to write inside protected read-only path: {path}")
    return path


def cohesion_patch_candidates(outputs_dir: str | Path | None = None) -> list[Path]:
    cfg = load_suite_config()
    root = Path(outputs_dir or cfg.get("outputs_dir") or r"F:\Claude\Claude outputs")
    if not root.exists():
        return []
    found: list[Path] = []
    for item in sorted(root.rglob("*.zip")):
        found.append(item)
    return found
