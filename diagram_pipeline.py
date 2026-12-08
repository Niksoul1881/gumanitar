"""Shared file names, fingerprints and Markdown conversion for Mermaid figures."""
from dataclasses import dataclass
import hashlib
from pathlib import Path
import re
from xml.etree import ElementTree

CLI_VERSION = "12.2.0"
RENDER_VERSION = f"mermaid-{CLI_VERSION}-paper-v2"
FENCE = re.compile(r"(?ms)^ *\x60{3}mermaid[ \t]*\n(.*?)^ *\x60{3}[ \t]*(?=\n|$)")
TITLE = re.compile(r"(?m)^\s*accTitle:[ \t]*([^\r\n\[\]<>]+)[ \t]*$")
SVG_NS = "{http://www.w3.org/2000/svg}"


@dataclass(frozen=True)
class Diagram:
    file: Path
    alt: str
    source: str
    fingerprint: str

    @property
    def marker(self):
        return f"<!-- mermaid-sha256: {self.fingerprint} -->"


def diagrams(path, text):
    matches = list(FENCE.finditer(text))
    if len(matches) != len(re.findall(r"(?m)^ *\x60{3}mermaid\b", text)):
        raise ValueError(f"{path.name}: malformed Mermaid fence")
    for number, block in enumerate(matches, 1):
        source = block[1]
        title = TITLE.search(source)
        if not title or not title[1].strip():
            raise ValueError(f"{path.name} diagram {number}: add accTitle: with a plain text description")
        if re.search(r"(?mi)%%\{|^\s*(?:click|link|href|image)\b|https?://", source):
            raise ValueError(f"{path.name} diagram {number}: external links and renderer directives are not supported")
        name = f"{path.stem}-mmd{number}.svg"
        fingerprint = hashlib.sha256((RENDER_VERSION + "\0" + source).encode("utf-8")).hexdigest()
        yield block, Diagram(path.with_name(name), title[1].strip(), source, fingerprint)


def validate_svg(text):
    if re.search(r"<!DOCTYPE|<!ENTITY", text, re.I):
        raise ValueError("Unexpected SVG declarations")
    svg = ElementTree.fromstring(text)
    if svg.tag != SVG_NS + "svg" or not svg.get("viewBox"):
        raise ValueError("Expected a sized Mermaid SVG")
    for node in svg.iter():
        if node.tag.rsplit("}", 1)[-1].lower() in {"script", "foreignobject", "image"}:
            raise ValueError("Unexpected embedded content in diagram")
        for key, value in node.attrib.items():
            name = key.rsplit("}", 1)[-1].lower()
            if name.startswith("on") or name in {"href", "src"} and not value.startswith("#"):
                raise ValueError("Unexpected links or handlers in diagram")


def has_current_svg(diagram):
    if not diagram.file.is_file():
        return False
    text = diagram.file.read_text(encoding="utf-8")
    if not text.startswith(diagram.marker + "\n"):
        return False
    validate_svg(text)
    return True


def diagram_markdown(path, text):
    chunks, start, names = [], 0, []
    for block, diagram in diagrams(path, text):
        if not has_current_svg(diagram):
            raise ValueError(f"{path.name}: {diagram.file.name} is missing or stale; run python build-diagrams.py")
        chunks.append(text[start:block.start()])
        chunks.append(f"![{diagram.alt}]({diagram.file.name})")
        start = block.end()
        names.append(diagram.file.name)
    chunks.append(text[start:])
    return "".join(chunks), names
