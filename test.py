from paddleocr import PaddleOCR
import sys
from pathlib import Path

def ocr_image(image_path: str):
    path = Path(image_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {image_path}")

    print(f"\n[OCR] Processing: {path.name}\n")

    # initialize once
    ocr = PaddleOCR(use_textline_orientation=True, lang="fr")

    result = ocr.predict(str(path))

    all_lines = []

    # safe parsing for new PaddleOCR output
    for item in result:
        try:
            box = item.get("rec_box") or item.get("box")
            text = item.get("rec_text")
            conf = item.get("rec_score")

            if box is None:
                continue

            y_pos = box[0][1]
            all_lines.append((y_pos, conf, text))

        except Exception:
            continue

    # sort top → bottom
    all_lines.sort(key=lambda x: x[0])

    print("\n--- Result (top to bottom) ---\n")
    for y, conf, text in all_lines:
        print(f"[{conf:.2f}] {text}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python ocr_paddle.py path/to/image.png")
        sys.exit(1)

    ocr_image(sys.argv[1])