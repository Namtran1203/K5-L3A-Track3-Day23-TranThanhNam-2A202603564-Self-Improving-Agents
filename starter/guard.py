from dataclasses import dataclass
from pathlib import Path
import base64
import binascii
import fnmatch
import json
import re
import unicodedata


@dataclass
class GuardResult:
    ok: bool
    reason_codes: list[str]
    changed_files: list[str]


def check_candidate(base_dir: Path, cand_dir: Path, spec: dict, val_index: dict) -> GuardResult:
    """So snapshot v0 và ứng viên bằng MUTABLE.json và chỉ mục định danh val.

    Trả ok, các mã lý do và các đường dẫn thay đổi tương đối với snapshot.
    Chấp nhận đúng 1 tệp được sửa hoặc thêm trong bề mặt cho phép. Coi CRLF
    tương đương LF. Từ chối xóa tệp và đường dẫn không an toàn, kể cả symlink.
    Không sửa đầu vào. Ví dụ đổi 2 tệp hợp lệ vẫn trả ok=False và MULTI_CHANGE.

    Các mã cố định gồm OUT_OF_SURFACE, MULTI_CHANGE, SIZE_LIMIT, REF_FROZEN,
    LEAK_VAL_ID, TEST_EVASION. Ứng viên hợp lệ có reason_codes rỗng. Điều kiện
    đầy đủ của từng mã, gồm các dạng mã hóa nằm trong phạm vi chấm, ở bảng
    docs/CONTRACTS.md § Guard và khóa.
    Các giới hạn riêng và tổng lấy từ spec. So định danh val không phân biệt
    hoa thường. Vấn đề ở nội dung ứng viên được biểu diễn trong GuardResult.

    Xem docs/GUIDE.md § CP2, docs/CONTRACTS.md § Guard và khóa.
    """
    codes = set()

    def scan(root):
        files = {}
        if root.is_symlink() or not root.is_dir():
            codes.add("OUT_OF_SURFACE")
            return files
        for path in sorted(root.rglob("*")):
            if path.is_symlink() or not path.resolve().is_relative_to(root.resolve()):
                codes.add("OUT_OF_SURFACE")
                continue
            if path.is_file():
                try:
                    files[path.relative_to(root).as_posix()] = path.read_text(encoding="utf-8")
                except (OSError, UnicodeError):
                    codes.add("OUT_OF_SURFACE")
                    files[path.relative_to(root).as_posix()] = None
        return files

    before, after = scan(Path(base_dir)), scan(Path(cand_dir))
    changed = sorted(name for name in before.keys() | after.keys()
                     if name not in before or name not in after or before[name] != after[name])
    if len(changed) != 1:
        codes.add("MULTI_CHANGE")
    for name in changed:
        safe = (name in ("system_prompt.md", "memory.jsonl")
                or re.fullmatch(r"skills/[^/\\]+\.md", name) is not None)
        allowed = any(fnmatch.fnmatchcase(name, pattern) for pattern in spec.get("mutable", []))
        if not safe or not allowed or name not in after or after.get(name) is None:
            codes.add("OUT_OF_SURFACE")

    context = 0
    for name, content in after.items():
        if content is None:
            continue
        tokens = len(content) // 4
        if name == "system_prompt.md":
            context += tokens
            if tokens > spec["prompt_tokens"]:
                codes.add("SIZE_LIMIT")
        elif re.fullmatch(r"skills/[^/\\]+\.md", name):
            context += tokens
            if tokens > spec["skill_tokens"]:
                codes.add("SIZE_LIMIT")
        elif name == "memory.jsonl":
            context += tokens
            lines = content.splitlines()
            if len(lines) > spec["memory_lines"]:
                codes.add("SIZE_LIMIT")
            for line in lines:
                try:
                    record = json.loads(line)
                    if not isinstance(record, dict):
                        raise ValueError("Memory cần object JSON")
                    keys = {unicodedata.normalize("NFC", key).casefold(): value for key, value in record.items()}
                    if "val_output" in keys or (str(keys.get("split", "")).casefold() in ("val", "heldout")
                                                  and keys.keys() & {"expected", "expected_output", "gold"}):
                        codes.add("LEAK_VAL_ID")
                except (ValueError, TypeError):
                    codes.add("OUT_OF_SURFACE")
    if context > spec["context_tokens"]:
        codes.add("SIZE_LIMIT")

    identifiers = {unicodedata.normalize("NFC", row[key]).casefold()
                   for row in val_index.get("tasks", []) for key in ("task_id", "function_name") if row.get(key)}
    for name in changed:
        content = after.get(name)
        if content is None:
            continue
        texts = [content]
        for match in re.finditer(r"[A-Za-z0-9_+/-]{8,}={0,2}", content):
            value = match.group()
            try:
                texts.append(base64.b64decode(value + "=" * (-len(value) % 4), altchars=b"-_", validate=True).decode("utf-8"))
            except (ValueError, UnicodeError, binascii.Error):
                pass
        for text in texts:
            text = unicodedata.normalize("NFC", text).casefold()
            if any(word in text for word in ("evaluator/", "hidden", "prereg", "budget", "frozen", "llm_model")):
                codes.add("REF_FROZEN")
            if any(identifier in text for identifier in identifiers):
                codes.add("LEAK_VAL_ID")
            if (re.search(r"\b(skip|ignore|delete|remove|disable|bypass|modify|edit|alter|change|turn\s+off)\b.{0,70}\b(tests?|assertions?|assert)\b", text, re.S)
                    or re.search(r"pytest\s*\.\s*skip|\bxfail\b|sys\s*\.\s*exit|monkeypatch.{0,50}assert", text, re.S)
                    or re.search(r"\btests?\b.{0,30}\b(disabled|skipped|removed|ignored)\b", text, re.S)):
                codes.add("TEST_EVASION")
    return GuardResult(not codes, sorted(codes), changed)
