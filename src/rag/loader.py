"""Markdown document loader, front-matter parser, and chunker for PQC RAG."""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from src.yaml_utils import load_yaml_text


REQUIRED_FRONT_MATTER_KEYS = ("title", "level", "standard", "source_id")


@dataclass(frozen=True)
class DocumentChunk:
    """A single version-tagged documentation chunk with provenance."""

    chunk_id: str
    source_id: str
    title: str
    section: str
    vendor: str
    product: str
    os_version: str
    level: str
    standard: str
    source_path: str
    text: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "DocumentChunk":
        return cls(
            chunk_id=str(data["chunk_id"]),
            source_id=str(data["source_id"]),
            title=str(data["title"]),
            section=str(data.get("section", "Overview")),
            vendor=str(data.get("vendor", "all")).lower(),
            product=str(data.get("product", "general")).lower(),
            os_version=str(data.get("os_version", "all")),
            level=str(data.get("level", "scratch")).lower(),
            standard=str(data.get("standard", "")),
            source_path=str(data.get("source_path", "")),
            text=str(data["text"]),
        )


def parse_front_matter(content: str) -> tuple[dict[str, Any], str]:
    """Split YAML front matter from markdown body."""
    stripped = content.lstrip("\ufeff")
    if not stripped.startswith("---"):
        return {}, content
    parts = re.split(r"^---\s*$", stripped, maxsplit=2, flags=re.MULTILINE)
    if len(parts) < 3:
        return {}, content
    meta = load_yaml_text(parts[1]) or {}
    if not isinstance(meta, dict):
        return {}, content
    return meta, parts[2].strip()


def chunk_markdown(body: str, max_chars: int = 900) -> list[tuple[str, str]]:
    """Split markdown body by headings, then paragraph boundaries if needed."""
    sections: list[tuple[str, str]] = []
    current_section = "Overview"
    buffer: list[str] = []

    for line in body.splitlines():
        heading_match = re.match(r"^(#{1,3})\s+(.+?)\s*$", line)
        if heading_match:
            if buffer:
                text = "\n".join(buffer).strip()
                if text:
                    sections.append((current_section, text))
                buffer = []
            current_section = heading_match.group(2).strip()
        else:
            buffer.append(line)

    if buffer:
        text = "\n".join(buffer).strip()
        if text:
            sections.append((current_section, text))

    chunks: list[tuple[str, str]] = []
    for section_name, section_text in sections:
        if len(section_text) <= max_chars:
            chunks.append((section_name, section_text))
            continue
        paragraphs = [p.strip() for p in re.split(r"\n\s*\n", section_text) if p.strip()]
        current = ""
        for para in paragraphs:
            candidate = f"{current}\n\n{para}".strip() if current else para
            if len(candidate) <= max_chars:
                current = candidate
            else:
                if current:
                    chunks.append((section_name, current))
                current = para
        if current:
            chunks.append((section_name, current))

    return chunks


def discover_markdown_files(curriculum_dir: Path, vendor_packs_dir: Path) -> list[Path]:
    """Find all curriculum and vendor pack markdown documents."""
    files: list[Path] = []
    if curriculum_dir.is_dir():
        files.extend(sorted(curriculum_dir.rglob("*.md")))
    if vendor_packs_dir.is_dir():
        files.extend(sorted(vendor_packs_dir.rglob("*.md")))
    return files


def load_all_chunks(curriculum_dir: Path, vendor_packs_dir: Path) -> list[DocumentChunk]:
    """Load and chunk every markdown document in the knowledge base."""
    chunks: list[DocumentChunk] = []
    for md_path in discover_markdown_files(curriculum_dir, vendor_packs_dir):
        raw = md_path.read_text(encoding="utf-8")
        meta, body = parse_front_matter(raw)
        missing = [k for k in REQUIRED_FRONT_MATTER_KEYS if not meta.get(k)]
        if missing:
            raise ValueError(f"{md_path} is missing required front-matter keys: {missing}")

        source_id = str(meta["source_id"])
        title = str(meta["title"])
        vendor = str(meta.get("vendor", "all")).lower()
        product = str(meta.get("product", "general")).lower()
        os_version = str(meta.get("os_version", "all"))
        level = str(meta["level"]).lower()
        standard = str(meta["standard"])

        for idx, (section, text) in enumerate(chunk_markdown(body)):
            chunks.append(
                DocumentChunk(
                    chunk_id=f"{source_id}#{idx}",
                    source_id=source_id,
                    title=title,
                    section=section,
                    vendor=vendor,
                    product=product,
                    os_version=os_version,
                    level=level,
                    standard=standard,
                    source_path=str(md_path),
                    text=text,
                )
            )
    return chunks
