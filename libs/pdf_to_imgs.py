from pathlib import Path

import fitz
import pymupdf
from PIL import Image


def pdf_to_imgs(
    pdf_path: Path,
) -> None:
    # 生成每頁的縮圖
    pdf_doc = fitz.open(pdf_path)
    for page_i in range(pdf_doc.page_count):
        page: pymupdf.Annot = pdf_doc.load_page(page_i)
        pix: fitz.Pixmap = page.get_pixmap()
        img = Image.frombytes(
            mode="RGB",
            size=(pix.width, pix.height),
            data=pix.samples,
        )
        img_path = pdf_path.parent / f"page_{page_i + 1}.png"
        img.save(img_path)


if __name__ == "__main__":
    pdf_to_imgs(
        pdf_path=(
            Path(__file__).parent.parent / "pdfs"
            
            / "智慧型電錶點位/智慧型電錶點位.pdf"
            # / "盈正PDU點位/盈正PDU點位.pdf"
        )
    )
