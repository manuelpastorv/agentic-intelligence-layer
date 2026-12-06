"""Extract bounded, traceable passages from local document formats.

Extraction does not establish semantic truth. PDF requires pdftotext; XLSX
requires openpyxl. All other supported formats use Python's standard library.
"""
import io
import json
import re
import shutil
import subprocess
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

EXTRACTOR_VERSION = 1
MAX_FILE_BYTES = 25_000_000
MAX_TEXT_CHARS = 3_000_000
CHUNK_CHARS = 1200
SUPPORTED = {".md", ".txt", ".csv", ".json", ".jsonl", ".docx", ".pptx", ".pdf", ".xlsx"}


class ExtractionError(ValueError):
    pass


def chunk_lines(lines, label="line"):
    """Preserve exact line ranges and split very long lines into character ranges."""
    chunks = []
    pending = []
    n = None
    size = 0
    def flush():
        nonlocal pending, n, size
        if pending and any(s.strip() for s in pending):
            chunks.append((f"{label}:{n}-{n+len(pending)-1}", "\n".join(pending)))
        pending, n, size = [], None, 0
    for idx, line in enumerate(lines, 1):
        if len(line) > CHUNK_CHARS:
            flush()
            for offset in range(0, len(line), CHUNK_CHARS):
                sub = line[offset:offset+CHUNK_CHARS]
                if sub.strip():
                    chunks.append((f"{label}:{idx}:chars:{offset+1}-{offset+len(sub)}", sub))
            continue
        if pending and (size + len(line) + 1 > CHUNK_CHARS or len(pending) >= 14):
            flush()
        if not pending:
            n = idx
        pending.append(line)
        size += len(line)+1
    flush()
    return chunks


def xml_member(z, name):
    try:
        info = z.getinfo(name)
    except KeyError as exc:
        raise ExtractionError(f"Required XML missing: {name}") from exc
    if info.file_size > MAX_TEXT_CHARS * 4:
        raise ExtractionError("Office XML exceeds size limit.")
    raw = z.read(info)
    if b"<!DOCTYPE" in raw.upper() or b"<!ENTITY" in raw.upper():
        raise ExtractionError("DTD/entity declarations rejected.")
    try:
        return ET.fromstring(raw)
    except ET.ParseError as exc:
        raise ExtractionError("Invalid Office XML.") from exc


def docx(data):
    ns = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        tree = xml_member(z, "word/document.xml")
        paragraphs = []
        for p in tree.iter(ns+"p"):
            paragraphs.append("".join(e.text or "" for e in p.iter(ns+"t")))
        return chunk_lines(paragraphs, "paragraph")


def pptx(data):
    ns = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        names = [n for n in z.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)]
        if len(names) > 1000:
            raise ExtractionError("Too many slides.")
        result = []
        for name in sorted(names, key=lambda n: int(re.search(r"slide(\d+)", n).group(1))):
            tree = xml_member(z, name)
            lines = [e.text or "" for e in tree.iter(ns+"t")]
            result.extend(chunk_lines(lines, "slide:"+str(re.search(r"slide(\d+)", name).group(1))+":text"))
        return result


def xlsx(data):
    try:
        import openpyxl
    except ImportError as exc:
        raise ExtractionError("XLSX needs optional dependency openpyxl.") from exc
    # Bound archive inflation before invoking the optional parser.
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        if sum(x.file_size for x in z.infolist()) > 75_000_000:
            raise ExtractionError("Workbook uncompressed size exceeds limit.")
    w = openpyxl.load_workbook(io.BytesIO(data), read_only=True, data_only=False, keep_links=False)
    try:
        result = []
        total = 0
        for s in w:
            if s.max_row and s.max_row > 100_000 or s.max_column and s.max_column > 512:
                raise ExtractionError("Workbook dimensions exceed reference limits.")
            lines = []
            for r, values in enumerate(s.iter_rows(values_only=True), 1):
                if r > 100_000 or len(values) > 512:
                    raise ExtractionError("Workbook dimensions exceed reference limits.")
                # JSON array preserves positional cells; formulas are text, not calculated.
                line = json.dumps(list(values), ensure_ascii=False, default=str)
                total += len(line)
                if total > MAX_TEXT_CHARS:
                    raise ExtractionError("Extracted workbook text exceeds limit.")
                lines.append(line)
            result.extend(chunk_lines(lines, "sheet:"+s.title+":row"))
        return result
    finally:
        w.close()


def extract(suffix, data, archive_path=None):
    if suffix not in SUPPORTED:
        raise ExtractionError(f"Unsupported format: {suffix or '(no extension)'}.")
    if len(data) > MAX_FILE_BYTES:
        raise ExtractionError("File exceeds 25 MB reference limit.")
    try:
        if suffix in {".md", ".txt", ".csv", ".json", ".jsonl"}:
            raw = data.decode("utf-8-sig")
            if "\x00" in raw:
                raise ExtractionError("NUL byte in text.")
            if len(raw) > MAX_TEXT_CHARS:
                raise ExtractionError("Extracted text exceeds limit.")
            result = chunk_lines(raw.splitlines())
        elif suffix == ".docx":
            result = docx(data)
        elif suffix == ".pptx":
            result = pptx(data)
        elif suffix == ".xlsx":
            result = xlsx(data)
        elif suffix == ".pdf":
            if not shutil.which("pdftotext"):
                raise ExtractionError("PDF needs optional pdftotext utility.")
            if archive_path is None:
                raise ExtractionError("PDF requires archived original.")
            completed = subprocess.run(["pdftotext", "-layout", str(archive_path), "-"],
                                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30, check=False)
            if completed.returncode:
                raise ExtractionError("PDF text extraction failed.")
            raw = completed.stdout.decode("utf-8", errors="strict")
            if len(raw) > MAX_TEXT_CHARS:
                raise ExtractionError("Extracted PDF text exceeds limit.")
            result = []
            for i, page in enumerate(raw.split("\f"), 1):
                result.extend(chunk_lines(page.splitlines(), f"page:{i}:line"))
        else:
            raise ExtractionError("Unsupported format.")
    except ExtractionError:
        raise
    except (UnicodeError, zipfile.BadZipFile, OSError, ValueError, KeyError, ET.ParseError, subprocess.TimeoutExpired) as exc:
        raise ExtractionError(f"Extraction failed: {type(exc).__name__}.") from exc
    # Optional format libraries may raise format-specific errors; callers quarantine
    # those failures with a bounded error category instead of serving old content.
    if not result:
        raise ExtractionError("No extractable text. Scanned PDFs require OCR.")
    if sum(len(txt) for _, txt in result) > MAX_TEXT_CHARS:
        raise ExtractionError("Extracted text exceeds limit.")
    return result
