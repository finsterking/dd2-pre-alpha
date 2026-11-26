"""Cut G-EB01 pack and set-title art from geb01_user_source.png.

Pillow is preferred for Lanczos resampling. OpenCV supplies the same workflow
when Pillow is unavailable in an offline environment. Reference files are read
only; this script writes only geb01_pack.png and geb01_logo.png beside itself.
"""

from pathlib import Path

import numpy as np
import cv2

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = None
    ImageDraw = None


HERE = Path(__file__).resolve().parent
SETS = HERE.parent.parent
SOURCE = HERE / "geb01_user_source.png"
REFERENCE_PACK = SETS / "g_bt01" / "pack" / "gbt01_pack.png"


def read_rgba(path: Path) -> np.ndarray:
    if Image is not None:
        return np.asarray(Image.open(path).convert("RGBA")).copy()
    data = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
    if data is None:
        raise FileNotFoundError(path)
    return cv2.cvtColor(data, cv2.COLOR_BGRA2RGBA)


def lanczos(array: np.ndarray, size: tuple[int, int]) -> np.ndarray:
    if Image is not None:
        return np.asarray(Image.fromarray(array).resize(size, Image.Resampling.LANCZOS)).copy()
    return cv2.resize(array, size, interpolation=cv2.INTER_LANCZOS4)


def save_rgba(path: Path, array: np.ndarray) -> None:
    if Image is not None:
        Image.fromarray(array, "RGBA").save(path)
    else:
        cv2.imwrite(str(path), cv2.cvtColor(array, cv2.COLOR_RGBA2BGRA))


def alpha_bbox(array: np.ndarray) -> tuple[int, int, int, int]:
    yy, xx = np.nonzero(array[:, :, 3])
    return int(xx.min()), int(yy.min()), int(xx.max() + 1), int(yy.max() + 1)


def make_pack(source: np.ndarray) -> np.ndarray:
    # Bounds include complete foil seals and exclude display box at right.
    crop = source[72:603, 43:308].copy()
    # Physical hang hole is transparent in source. References show it black.
    a = crop[:, :, 3:4].astype(np.float32) / 255
    crop[:, :, :3] = np.rint(crop[:, :, :3].astype(np.float32) * a).astype(np.uint8)
    crop[:, :, 3] = 255

    ref = read_rgba(REFERENCE_PACK)
    x0, y0, x1, y1 = alpha_bbox(ref)
    resized = lanczos(crop, (x1 - x0, y1 - y0))
    result = np.zeros_like(ref)
    result[y0:y1, x0:x1, :3] = resized[:, :, :3]
    # Copy exact outer silhouette, including seal corners, from reference.
    result[:, :, 3] = ref[:, :, 3]
    result[result[:, :, 3] == 0, :3] = 0
    return result


def title_mask(width: int, height: int, left: int, top: int) -> np.ndarray:
    # Hand-traced boundary of silver title plaque and subtitle ribbon.
    outline = [
        (40, 479), (62, 472), (66, 451), (61, 439),
        (69, 441), (79, 445), (135, 445), (179, 444),
        (212, 442), (270, 439), (306, 436), (296, 454),
        (301, 464), (294, 476), (299, 483), (295, 489),
        (69, 489), (67, 484), (40, 487),
    ]
    # Fourfold drawing gives clean fractional alpha at irregular diagonals.
    scale = 4
    points = [((x - left) * scale, (y - top) * scale) for x, y in outline]
    if Image is not None:
        mask = Image.new("L", (width * scale, height * scale), 0)
        ImageDraw.Draw(mask).polygon(points, fill=255)
        return np.asarray(mask.resize((width, height), Image.Resampling.LANCZOS))
    mask = np.zeros((height * scale, width * scale), np.uint8)
    cv2.fillPoly(mask, [np.asarray(points, np.int32)], 255)
    return cv2.resize(mask, (width, height), interpolation=cv2.INTER_LANCZOS4)


def make_logo(source: np.ndarray) -> np.ndarray:
    left, top, right, bottom = 37, 433, 310, 493
    crop = source[top:bottom, left:right].copy()
    outline = title_mask(right - left, bottom - top, left, top)
    rgb = crop[:, :, :3]
    # Refine traced edge against white pack background. Strong dark/colorful
    # pixels inside plaque anchor foreground; white edge pixels anchor back.
    labels = np.where(outline > 0, cv2.GC_PR_FGD, cv2.GC_BGD).astype(np.uint8)
    inner = cv2.erode((outline > 0).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    minimum = np.min(rgb, axis=2)
    chroma = np.max(rgb, axis=2) - minimum
    labels[inner & ((minimum < 160) | (chroma > 50))] = cv2.GC_FGD
    labels[(outline > 0) & (minimum > 225) & ~inner] = cv2.GC_PR_BGD
    background_model = np.zeros((1, 65), np.float64)
    foreground_model = np.zeros((1, 65), np.float64)
    cv2.grabCut(rgb, labels, None, background_model, foreground_model, 5, cv2.GC_INIT_WITH_MASK)
    segmented = np.where(
        (labels == cv2.GC_FGD) | (labels == cv2.GC_PR_FGD), 255, 0
    ).astype(np.uint8)
    mask = np.minimum(segmented, outline)
    mask = cv2.GaussianBlur(mask, (3, 3), 0.5)
    crop[:, :, 3] = np.minimum(crop[:, :, 3], mask)
    crop[crop[:, :, 3] == 0, :3] = 0

    # Keep natural aspect ratio; title's opaque width lands near 2000 px.
    scale = 2000 / (306 - 40)
    result = lanczos(crop, (round(crop.shape[1] * scale), round(crop.shape[0] * scale)))
    result[result[:, :, 3] == 0, :3] = 0
    return result


def main() -> None:
    source = read_rgba(SOURCE)
    if source.shape != (680, 800, 4):
        raise ValueError(f"Unexpected source shape: {source.shape}")
    for name, array in (
        ("geb01_pack.png", make_pack(source)),
        ("geb01_logo.png", make_logo(source)),
    ):
        save_rgba(HERE / name, array)
        print(f"{name}: {array.shape[1]}x{array.shape[0]} RGBA; alpha bbox {alpha_bbox(array)}")


if __name__ == "__main__":
    main()
