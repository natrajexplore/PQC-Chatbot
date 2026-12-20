"""YAML loading helper using PyYAML when installed, with a small offline fallback."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

try:
    import yaml  # type: ignore
except ImportError:  # pragma: no cover - fallback used only without PyYAML
    yaml = None


def _parse_scalar(raw: str) -> Any:
    value = raw.strip()
    if value == "" or value.lower() in {"null", "none", "~"}:
        return None
    if value.lower() == "true":
        return True
    if value.lower() == "false":
        return False
    if value.startswith("[") and value.endswith("]"):
        try:
            return json.loads(value)
        except json.JSONDecodeError:
            inner = value[1:-1].strip()
            if not inner:
                return []
            return [_parse_scalar(part) for part in inner.split(",")]
    if (value.startswith('"') and value.endswith('"')) or (
        value.startswith("'") and value.endswith("'")
    ):
        quote = value[0]
        unquoted = value[1:-1]
        if quote == '"':
            return bytes(unquoted, "utf-8").decode("unicode_escape")
        return unquoted.replace("''", "'")
    if re.fullmatch(r"-?\d+", value):
        return int(value)
    if re.fullmatch(r"-?\d+\.\d+", value):
        return float(value)
    return value


def _split_comment(line: str) -> str:
    in_single = False
    in_double = False
    escaped = False
    for idx, ch in enumerate(line):
        if escaped:
            escaped = False
            continue
        if ch == "\\" and in_double:
            escaped = True
            continue
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        elif ch == "#" and not in_single and not in_double:
            if idx == 0 or line[idx - 1].isspace():
                return line[:idx].rstrip()
    return line.rstrip()


def _fallback_safe_load(text: str) -> Any:
    """Minimal indentation-based YAML parser for vendor pack metadata/rules."""
    raw_lines: list[tuple[int, str]] = []
    for raw in text.splitlines():
        cleaned = _split_comment(raw)
        if not cleaned.strip():
            continue
        indent = len(cleaned) - len(cleaned.lstrip(" "))
        raw_lines.append((indent, cleaned.lstrip(" ")))

    if not raw_lines:
        return {}

    def parse_block(index: int, base_indent: int) -> tuple[Any, int]:
        if raw_lines[index][1].startswith("- "):
            return parse_list(index, base_indent)
        return parse_dict(index, base_indent)

    def parse_dict(index: int, base_indent: int) -> tuple[dict[str, Any], int]:
        result: dict[str, Any] = {}
        while index < len(raw_lines):
            indent, content = raw_lines[index]
            if indent < base_indent or content.startswith("- "):
                break
            if ":" not in content:
                raise ValueError(f"Invalid YAML mapping line: {content!r}")
            key, rest = content.split(":", 1)
            key = key.strip()
            rest = rest.strip()
            index += 1
            if rest:
                result[key] = _parse_scalar(rest)
            elif index < len(raw_lines) and raw_lines[index][0] > indent:
                nested, index = parse_block(index, raw_lines[index][0])
                result[key] = nested
            else:
                result[key] = None
        return result, index

    def parse_list(index: int, base_indent: int) -> tuple[list[Any], int]:
        items: list[Any] = []
        while index < len(raw_lines):
            indent, content = raw_lines[index]
            if indent < base_indent or not content.startswith("- "):
                break
            item_text = content[2:].strip()
            index += 1
            if ":" in item_text and not item_text.startswith(('"', "'", "[")):
                key, rest = item_text.split(":", 1)
                entry: dict[str, Any] = {key.strip(): _parse_scalar(rest)}
                if index < len(raw_lines) and raw_lines[index][0] > indent:
                    more, index = parse_dict(index, raw_lines[index][0])
                    entry.update(more)
                items.append(entry)
            else:
                items.append(_parse_scalar(item_text))
        return items, index

    parsed, _ = parse_block(0, raw_lines[0][0])
    return parsed


def load_yaml_file(path: Path) -> Any:
    """Load a YAML file safely."""
    text = path.read_text(encoding="utf-8")
    if yaml is not None:
        return yaml.safe_load(text)
    return _fallback_safe_load(text)


def load_yaml_text(text: str) -> Any:
    """Load YAML from a string safely."""
    if yaml is not None:
        return yaml.safe_load(text)
    return _fallback_safe_load(text)
