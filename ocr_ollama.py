import base64
import os
import sys
import io
from pathlib import Path
import pypdfium2 as pdfium
from PIL import Image

def ocr_image(image_path: str) -> str:
    """Run GLM-OCR on a local image or PDF file."""
    
    path = Path(image_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    images_to_process = []

    if path.suffix.lower() == ".pdf":
        print(f"[PDF] Rendering: {path.name}")
        pdf = pdfium.PdfDocument(str(path))
        # Process the first page for now
        page = pdf[0]
        bitmap = page.render(scale=2) # 2x scale for better OCR
        pil_image = bitmap.to_pil()
        
        buffered = io.BytesIO()
        pil_image.save(buffered, format="JPEG")
        image_data = base64.b64encode(buffered.getvalue()).decode("utf-8")
        images_to_process.append(image_data)
        pdf.close()
    else:
        with open(path, "rb") as f:
            image_data = base64.b64encode(f.read()).decode("utf-8")
        images_to_process.append(image_data)

    print(f"[OCR] Processing: {path.name}")

    import urllib.request, json as _json

    payload = _json.dumps({
        "model": "glm-ocr",
        "prompt": "Text Recognition:",
        "images": images_to_process,
        "stream": False,
        "options": {
            "temperature": 0,
            "top_p": 0.00001,
            "top_k": 1,
            "num_ctx": 16384,
            "num_predict": 8192,
            "repeat_penalty": 1.1
        }
    }).encode()

    req = urllib.request.Request(
        "http://localhost:11434/api/generate",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:
        with urllib.request.urlopen(req) as resp:
            result = _json.loads(resp.read())
            return result.get("response", "").strip()
    except Exception as e:
        return f"Error during OCR request: {e}"

def ocr_folder(folder_path: str, extensions=(".png", ".jpg", ".jpeg", ".pdf")):
    """Run OCR on all images/PDFs in a folder."""
    
    folder = Path(folder_path)
    files = [f for f in sorted(folder.iterdir()) if f.suffix.lower() in extensions]

    if not files:
        print(f"No images or PDFs found in {folder_path}")
        return

    print(f"\nFound {len(files)} file(s) in {folder_path}\n")
    print("=" * 60)

    results = {}
    for file in files:
        try:
            text = ocr_image(file)
            results[file.name] = text
            print(f"\n--- {file.name} ---")
            print(text)
            print("=" * 60)
        except Exception as e:
            print(f"[ERROR] {file.name}: {e}")

    return results


# ─── MAIN ─────────────────────────────────────────────────────
if __name__ == "__main__":
    
    if len(sys.argv) < 2:
        print("Usage:")
        print("  Single file:  python ocr_ollama.py path/to/image.png")
        print("  Full folder:  python ocr_ollama.py path/to/folder/")
        sys.exit(1)

    target = sys.argv[1]

    if os.path.isdir(target):
        ocr_folder(target)
    else:
        result = ocr_image(target)
        print("\n--- Result ---")
        print(result)