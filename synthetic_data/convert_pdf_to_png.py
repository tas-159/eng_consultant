import fitz  # PyMuPDF
import os
from PIL import Image

# ===== CONFIGURATION =====
INPUT_FOLDER = r"C:\s2\projet_consultant\EXMPLAIRE\temp1"   # Your PDF folder
OUTPUT_FOLDER = r"C:\s2\projet_consultant\EXMPLAIRE\png_temp1"  # Output folder
TARGET_DPI = 300
# =========================

# Check / create folders
if not os.path.exists(INPUT_FOLDER):
    print(f"❌ Input folder NOT found:\n   {INPUT_FOLDER}\n")
    print("💡 Tips:")
    print("   1. Check for typos in the path")
    print("   2. Make sure the folder actually exists")
    print("   3. Watch out for trailing spaces in the path")
    print("   4. Try dragging the folder into this cell to get the exact path")
    raise SystemExit

os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# Get all PDF files
pdf_files = [f for f in os.listdir(INPUT_FOLDER) if f.lower().endswith('.pdf')]

if not pdf_files:
    print(f"⚠️ No PDF files found in:\n   {INPUT_FOLDER}")
else:
    print(f"✅ Found {len(pdf_files)} PDF file(s).\n")

    for pdf_file in pdf_files:
        pdf_path = os.path.join(INPUT_FOLDER, pdf_file)
        doc = fitz.open(pdf_path)

        print(f"📄 {pdf_file} — {doc.page_count} page(s)")

        for page_num in range(doc.page_count):
            page = doc[page_num]
            zoom = TARGET_DPI / 72
            mat = fitz.Matrix(zoom, zoom)
            pix = page.get_pixmap(matrix=mat)

            base_name = os.path.splitext(pdf_file)[0]
            output_name = f"{base_name}_page{page_num + 1}.png"
            output_path = os.path.join(OUTPUT_FOLDER, output_name)

            pix.save(output_path)

            # Verify
            img = Image.open(output_path)
            width, height = img.size
            dpi = img.info.get('dpi', 'Not set')

            print(f"   ✅ Page {page_num + 1}: {width} x {height} px | DPI: {dpi}")

        doc.close()
        print()

    print(f"🎉 Done! Output saved to:\n   {OUTPUT_FOLDER}")