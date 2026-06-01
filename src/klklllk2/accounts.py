from __future__ import annotations

import csv
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class AccountRecord:
    account: str
    display_name: str = ""
    group: str = ""
    expected_topics: tuple[str, ...] = ()
    priority: str = ""
    notes: str = ""


def load_account_database(path: str | Path | None) -> dict[str, AccountRecord]:
    if path is None:
        return {}

    source = Path(path)
    if not source.exists():
        raise FileNotFoundError(source)

    suffix = source.suffix.lower()
    if suffix == ".csv":
        rows = _read_csv(source)
    elif suffix == ".jsonl":
        rows = _read_jsonl(source)
    elif suffix == ".json":
        rows = _read_json(source)
    else:
        raise ValueError(f"Unsupported account database format: {source.suffix}")

    records = [_row_to_account(row) for row in rows]
    return {record.account: record for record in records if record.account != "unknown"}


def normalize_account(account: str | None) -> str:
    value = (account or "").strip()
    if not value:
        return "unknown"
    return value if value.startswith("@") else f"@{value}"


def _read_csv(path: Path) -> list[dict[str, Any]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    with path.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            line = line.strip()
            if not line:
                continue
            value = json.loads(line)
            if not isinstance(value, dict):
                raise ValueError(f"JSONL line {line_number} is not an object")
            rows.append(value)
    return rows


def _read_json(path: Path) -> list[dict[str, Any]]:
    with path.open("r", encoding="utf-8") as handle:
        value = json.load(handle)
    if isinstance(value, dict) and isinstance(value.get("accounts"), list):
        value = value["accounts"]
    if not isinstance(value, list):
        raise ValueError("Account JSON must be a list or an object with an 'accounts' list")
    if not all(isinstance(item, dict) for item in value):
        raise ValueError("Account JSON entries must be objects")
    return value


def _row_to_account(row: dict[str, Any]) -> AccountRecord:
    normalized = {str(key).strip().lower(): value for key, value in row.items()}
    account = normalize_account(str(_first(normalized, "account", "handle", "username", "screen_name") or ""))
    expected_topics = _first(normalized, "expected_topics", "topics", "topic")
    return AccountRecord(
        account=account,
        display_name=str(_first(normalized, "display_name", "name") or "").strip(),
        group=str(_first(normalized, "group", "segment", "list") or "").strip(),
        expected_topics=_split_topics(expected_topics),
        priority=str(_first(normalized, "priority", "tier") or "").strip(),
        notes=str(_first(normalized, "notes", "description") or "").strip(),
    )


def _first(row: dict[str, Any], *keys: str) -> Any | None:
    for key in keys:
        value = row.get(key)
        if value is not None and str(value).strip():
            return value
    return None


def _split_topics(value: Any | None) -> tuple[str, ...]:
    if value is None:
        return ()
    if isinstance(value, list):
        return tuple(dict.fromkeys(str(item).strip() for item in value if str(item).strip()))
    value = str(value)
    separators = [";", ","]
    items = [value]
    for separator in separators:
        if separator in value:
            items = value.split(separator)
            break
    return tuple(item.strip() for item in items if item.strip())
