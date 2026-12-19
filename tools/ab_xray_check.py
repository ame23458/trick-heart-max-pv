"""Generate red (Frame A) vs cyan (Frame B) linework X-ray overlay for A/B structural QC.

Checks that cuff length, collar height, bracelets, icons, and silhouette align cleanly
while preserving authentic 3774. hand-redrawn boiling linework jitter (2-6px).
"""
import sys
import cv2
import numpy as np


def make_xray(path_a: str, path_b: str, out_path: str, thresh: int = 65):
    a = cv2.imread(path_a)
    b = cv2.imread(path_b)
    if a is None or b is None:
        raise FileNotFoundError(f"Missing image: {path_a} or {path_b}")
    if a.shape != b.shape:
        b = cv2.resize(b, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_AREA)

    ga = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY)
    gb = cv2.cvtColor(b, cv2.COLOR_BGR2GRAY)
    la = ga < thresh
    lb = gb < thresh

    # Auto-crop around union of dark linework with padding
    union = la | lb
    ys, xs = np.where(union)
    if len(ys) > 0:
        y0, y1 = max(0, int(ys.min()) - 40), min(ga.shape[0], int(ys.max()) + 40)
        x0, x1 = max(0, int(xs.min()) - 40), min(ga.shape[1], int(xs.max()) + 40)
        la, lb = la[y0:y1, x0:x1], lb[y0:y1, x0:x1]

    out = np.full((la.shape[0], la.shape[1], 3), 255, dtype=np.uint8)
    out[la] = [0, 0, 220]       # Red = Frame A
    out[lb] = [220, 180, 0]     # Cyan = Frame B
    out[la & lb] = [20, 20, 20] # Black = Overlap
    cv2.imwrite(out_path, out)

    overlap = int((la & lb).sum())
    only_a = int((la & ~lb).sum())
    only_b = int((lb & ~la).sum())
    print(f"X-ray saved: {out_path} | overlap={overlap}, onlyA={only_a}, onlyB={only_b}")


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Usage: python ab_xray_check.py <frame_a.png> <frame_b.png> <out_xray.png>")
        sys.exit(1)
    make_xray(sys.argv[1], sys.argv[2], sys.argv[3])
