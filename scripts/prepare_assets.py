import shutil
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
RAW_DIR = ASSETS_DIR / "raw"
ARTIFACT_DIR = Path(r"C:\Users\Dinh Anh\.gemini\antigravity\brain\7e40803a-7e7a-4b92-81b9-71c16dc5202f")

RAW_MAP = {
    "paper": ARTIFACT_DIR / "raw_paper_texture_1798736737345.jpg",
    "dao": ARTIFACT_DIR / "raw_dao_cover_1798736750210.jpg",
    "mai": ARTIFACT_DIR / "raw_mai_cover_1798736741801.jpg",
    "skyline": ARTIFACT_DIR / "raw_skyline_sketch_1798736738161.jpg",
    "goat": ARTIFACT_DIR / "raw_goat_seal_v2_1798736756748.jpg",
    "floral_p2": ARTIFACT_DIR / "raw_floral_p2_shallow_1798736759339.jpg",
}


def copy_raw():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    for key, src in RAW_MAP.items():
        if not src.exists():
            raise FileNotFoundError(f"Missing generated image: {src}")
        shutil.copy2(src, RAW_DIR / src.name)


def prepare_paper_texture():
    img = Image.open(RAW_MAP["paper"]).convert("RGB")
    img = img.resize((1500, 2100), Image.Resampling.LANCZOS)
    arr = np.array(img, dtype=np.float32)
    # Gently normalize average tone toward #F7F3E8 (247, 243, 232) while keeping fiber contrast
    target = np.array([247.0, 243.0, 232.0], dtype=np.float32)
    mean_rgb = arr.mean(axis=(0, 1))
    arr = arr + (target - mean_rgb) * 0.75
    out = Image.fromarray(np.clip(np.round(arr), 0, 255).astype(np.uint8), mode="RGB")
    out.save(ASSETS_DIR / "paper-texture.png", format="PNG", optimize=True)
    print("Saved paper-texture.png (1500x2100)")


def extract_watercolor(src: Path, dst: Path, feather_edges: tuple[str, ...] = (), max_dim: int = 1200):
    img = Image.open(src).convert("RGB")
    if max(img.size) > max_dim:
        img.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)
    arr = np.array(img, dtype=np.float32)
    h, w, _ = arr.shape

    min_c = arr.min(axis=2)
    max_c = arr.max(axis=2)
    chroma = max_c - min_c
    dist_white = np.sqrt(np.sum((255.0 - arr) ** 2, axis=2))

    # Neutral near-white -> transparent; preserve pale pink/yellow petals
    t_dist = np.clip((dist_white - 10.0) / 26.0, 0.0, 1.0)
    t_chr = np.clip((chroma - 4.0) / 10.0, 0.0, 1.0)
    t_dark = np.clip((242.0 - min_c) / 22.0, 0.0, 1.0)
    alpha = np.maximum(t_chr, t_dark) * t_dist

    # Un-premultiply slightly against white for clean edges without white halo
    safe_a = np.maximum(alpha[:, :, None], 0.08)
    rgb = np.where(
        alpha[:, :, None] > 0.02,
        np.clip((arr - 255.0 * (1.0 - safe_a)) / safe_a, 0, 255),
        arr,
    )

    if feather_edges:
        feather = 40.0
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        mask = np.ones((h, w), dtype=np.float32)
        if "top" in feather_edges:
            mask = np.minimum(mask, np.clip(yy / feather, 0.0, 1.0))
        if "bottom" in feather_edges:
            mask = np.minimum(mask, np.clip((h - 1 - yy) / feather, 0.0, 1.0))
        if "left" in feather_edges:
            mask = np.minimum(mask, np.clip(xx / feather, 0.0, 1.0))
        if "right" in feather_edges:
            mask = np.minimum(mask, np.clip((w - 1 - xx) / feather, 0.0, 1.0))
        alpha = alpha * mask

    rgba = np.dstack([rgb, np.clip(alpha * 255.0, 0, 255)]).astype(np.uint8)
    out = Image.fromarray(rgba, mode="RGBA")
    bbox = out.getbbox()
    if bbox:
        out = out.crop(bbox)
    out.save(dst, format="PNG", optimize=True)
    print(f"Saved {dst.name} ({out.size[0]}x{out.size[1]})")


def extract_skyline_sketch():
    img = Image.open(RAW_MAP["skyline"]).convert("L")
    img.thumbnail((1400, 1400), Image.Resampling.LANCZOS)
    lum = np.array(img, dtype=np.float32)
    h, w = lum.shape

    alpha = np.clip((248.0 - lum) / 165.0, 0.0, 1.0)
    # Soft elliptical edge vignette
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx = (xx - w / 2.0) / (w / 2.0)
    ny = (yy - h / 2.0) / (h / 2.0)
    r = np.sqrt(nx ** 2 + ny ** 2)
    vignette = np.clip(1.0 - (r - 0.72) / 0.28, 0.0, 1.0)
    alpha = alpha * vignette

    slate = np.zeros((h, w, 3), dtype=np.uint8)
    slate[:, :, 0] = 74   # #4A5568
    slate[:, :, 1] = 85
    slate[:, :, 2] = 104
    rgba = np.dstack([slate, np.clip(alpha * 255.0, 0, 255).astype(np.uint8)])
    out = Image.fromarray(rgba, mode="RGBA")
    out.save(ASSETS_DIR / "skyline-sketch.png", format="PNG", optimize=True)
    print(f"Saved skyline-sketch.png ({out.size[0]}x{out.size[1]})")


def extract_goat_seal():
    img = Image.open(RAW_MAP["goat"]).convert("RGB")
    arr = np.array(img, dtype=np.float32)
    # Since ink is red, green/blue channels drop sharply on ink
    min_gb = np.minimum(arr[:, :, 1], arr[:, :, 2])
    ink = np.clip((245.0 - min_gb) / 170.0, 0.0, 1.0)

    h, w = ink.shape
    crimson = np.zeros((h, w, 3), dtype=np.uint8)
    crimson[:, :, 0] = 200  # #C81E25
    crimson[:, :, 1] = 30
    crimson[:, :, 2] = 37
    rgba = np.dstack([crimson, np.clip(ink * 255.0, 0, 255).astype(np.uint8)])
    out = Image.fromarray(rgba, mode="RGBA")
    bbox = out.getbbox()
    if bbox:
        pad = int(max(bbox[2] - bbox[0], bbox[3] - bbox[1]) * 0.04)
        x0 = max(0, bbox[0] - pad)
        y0 = max(0, bbox[1] - pad)
        x1 = min(w, bbox[2] + pad)
        y1 = min(h, bbox[3] + pad)
        out = out.crop((x0, y0, x1, y1))
    out.thumbnail((600, 600), Image.Resampling.LANCZOS)
    out.save(ASSETS_DIR / "goat-seal-2027.png", format="PNG", optimize=True)
    print(f"Saved goat-seal-2027.png ({out.size[0]}x{out.size[1]})")


if __name__ == "__main__":
    copy_raw()
    prepare_paper_texture()
    extract_watercolor(RAW_MAP["dao"], ASSETS_DIR / "dao-blossom-cover.png", feather_edges=("top", "right"))
    extract_watercolor(RAW_MAP["mai"], ASSETS_DIR / "mai-blossom-cover.png", feather_edges=("top", "left"))
    extract_watercolor(RAW_MAP["floral_p2"], ASSETS_DIR / "floral-spray-p2.png", feather_edges=("top", "bottom", "left", "right"))
    extract_skyline_sketch()
    extract_goat_seal()
