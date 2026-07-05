import easyocr
from pathlib import Path

reader = easyocr.Reader(['ar', 'fr', 'en'], gpu=False)

img_path = Path(r"C:\s2\projet_consultant\EXMPLAIRE\png_temp1\10.png")

result = reader.readtext(str(img_path), detail=0)

print(" ".join(result))