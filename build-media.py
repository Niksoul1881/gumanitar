"""Generate lossless WebP previews for PNG illustrations in the vault."""
from pathlib import Path
import hashlib
import io
import json
from PIL import Image

root = Path(__file__).resolve().parent
assets = root / "site/assets"
vault = root / "vault"
previews = {}
for path in sorted((vault / "01_Области").rglob("*.png")):
    original = path.read_bytes()
    fingerprint = hashlib.sha256(original).hexdigest()
    if path.name in previews:
        raise ValueError(f"Duplicate PNG filename: {path.name}")
    with Image.open(io.BytesIO(original)) as decoded:
        img = decoded.convert("RGBA" if "A" in decoded.getbands() or "transparency" in decoded.info else "RGB")
    choices = []
    for width in sorted({min(480, img.width), img.width}):
        picture = img if width == img.width else img.resize((width, round(img.height * width / img.width)), Image.Resampling.LANCZOS)
        encoded = io.BytesIO()
        picture.save(encoded, "WEBP", lossless=True, method=6)
        body = encoded.getvalue()
        choices.append((width, body))
    full = choices[-1][1]
    choices = [(width, body) for width, body in choices if width == img.width or len(body) < len(full) * .9]
    revision = hashlib.sha256(b"".join(body for _, body in choices)).hexdigest()[:12]
    variants = []
    for width, body in choices:
        name = f"{path.stem}-{revision}-{width}.webp"
        (assets / name).write_bytes(body)
        variants.append({"file": name, "width": width, "sha256": hashlib.sha256(body).hexdigest()})
    previews[path.name] = {"original": fingerprint, "variants": variants}
    print(path.name, len(original), "->", ", ".join(str(len(body)) for w, body in choices if any(v["width"] == w for v in variants)))
(vault / "_служебное/media-previews.json").write_text(json.dumps(previews, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
