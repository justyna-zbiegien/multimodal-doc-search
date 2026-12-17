from pathlib import Path
from pdf2image import convert_from_path

pdf_path = Path("data/polska-w-liczbach-2026.pdf")
out_dir = Path("data/pages/pdf")
out_dir.mkdir(parents=True, exist_ok=True)

images = convert_from_path(pdf_path, dpi=150)

for i, image in enumerate(images, start=1):
    image.save(out_dir / f"page_{i:03d}.png")

print(f"Zapisano {len(images)} stron")