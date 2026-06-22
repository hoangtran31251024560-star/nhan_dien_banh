import cv2
import numpy as np
import glob, sys

def detect_hsv(frame_bgr):
    h_img, w_img = frame_bgr.shape[:2]
    hsv = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2HSV)

    metal_mask = cv2.inRange(hsv,
                             np.array([0, 0, 90],   dtype=np.uint8),
                             np.array([180, 50, 255], dtype=np.uint8))
    fg_mask = cv2.bitwise_not(metal_mask)

    shadow_mask = cv2.inRange(hsv,
                              np.array([0, 0, 0],    dtype=np.uint8),
                              np.array([180, 255, 55], dtype=np.uint8))
    fg_mask = cv2.bitwise_and(fg_mask, cv2.bitwise_not(shadow_mask))

    k1 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (30, 30))
    k2 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
    fg_mask = cv2.morphologyEx(fg_mask, cv2.MORPH_CLOSE, k1)
    fg_mask = cv2.morphologyEx(fg_mask, cv2.MORPH_OPEN, k2)

    contours, _ = cv2.findContours(fg_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    pad = 10
    min_area = max(1500, int(w_img * h_img * 0.005))
    max_area = w_img * h_img * 0.88
    regions = []
    out = frame_bgr.copy()

    for c in contours:
        area = cv2.contourArea(c)
        if not (min_area < area < max_area):
            continue
        x, y, bw, bh = cv2.boundingRect(c)
        ar = bw / bh if bh > 0 else 0
        if ar < 0.12 or ar > 9.0:
            continue
        x1, y1 = max(0, x-pad), max(0, y-pad)
        x2, y2 = min(w_img, x+bw+pad), min(h_img, y+bh+pad)
        regions.append((x1, y1, x2, y2))
        cv2.rectangle(out, (x1, y1), (x2, y2), (0, 255, 0), 3)
        cv2.putText(out, f"{area:.0f}", (x1+4, y1+22),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,255,0), 2)

    if len(regions) < 2:
        rows, cols = 2, 3
        cell_h, cell_w = h_img // rows, w_img // cols
        for r in range(rows):
            for c_ in range(cols):
                x1 = c_ * cell_w
                y1 = r * cell_h
                x2 = min(w_img, x1 + cell_w)
                y2 = min(h_img, y1 + cell_h)
                cv2.rectangle(out, (x1, y1), (x2, y2), (0, 165, 255), 2)
        print(f"[FALLBACK] Grid 2x3 used (HSV found only {len(regions)} region)")
    else:
        print(f"[HSV] OK - {len(regions)} regions found")

    cv2.imshow("FG Mask", fg_mask)
    cv2.imshow("Result", out)
    cv2.waitKey(0)
    cv2.destroyAllWindows()

images = sorted(glob.glob(r"captured_images\*.jpg") + glob.glob(r"captured_images\*.png"))
if images:
    path = images[-1]
else:
    print("No images in captured_images/ - please upload or capture first")
    sys.exit(1)

print(f"Testing: {path}")
frame = cv2.imread(path)
detect_hsv(frame)
