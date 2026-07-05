import easyocr
from pathlib import Path
from bidi.algorithm import get_display
from arabic_reshaper import reshape

# --- CONFIGURATION ---
IMAGE_PATH = r"C:\s2\projet_consultant\EXMPLAIRE\png_temp1\10.png"
# ---------------------

def extract_text():
    # 1. Check file
    if not Path(IMAGE_PATH).exists():
        print(f"Error: File not found at {IMAGE_PATH}")
        return

    # 2. Initialize EasyOCR reader with Arabic and English
    print("Initializing EasyOCR reader (Arabic + English) with GPU acceleration...")
    reader = easyocr.Reader(['ar', 'en'], gpu=True)

    # 3. Extract text from im
    # age
    print(f"Processing image: {IMAGE_PATH}")
    result = reader.readtext(str(IMAGE_PATH), detail=1)  # detail=1 to get confidence scores

    # 4. Format and display results
    if result:
        print("\n--- Extracted Text (Arabic RTL with proper shaping) ---")
        
        for (bbox, text, confidence) in result:
            # Step 1: Reshape Arabic letters for proper joining
            shaped_text = reshape(text)
            # Step 2: Apply RTL direction for proper display
            rtl_text = get_display(shaped_text)
            print(f"{rtl_text} (confidence: {confidence:.2f})")
        
        print("----------------------")
        
        # Also print full combined text
        print("\n--- Full Text Combined ---")
        full_text = " ".join([text for (bbox, text, confidence) in result])
        shaped_full = reshape(full_text)
        rtl_full = get_display(shaped_full)
        print(rtl_full)
        print("----------------------")
    else:
        print("No text detected in the image.")

if __name__ == "__main__":
    extract_text()
    input("\nPress Enter to exit...")