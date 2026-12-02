from pathlib import Path
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader


def extract_pdf_pages(pdf_path: str | Path) -> list[dict]:
    """逐頁擷取 PDF 文字，並保留檔名與頁碼資訊。"""
    path = Path(pdf_path)
    if not path.exists():
        raise FileNotFoundError(f"找不到檔案：{path}")

    reader = PdfReader(str(path))
    total_pages = len(reader.pages)
    pages_data = []

    for idx, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        if not text:
            continue
        pages_data.append({
            "source": path.name,
            "page": f"{idx}/{total_pages}",
            "text": text,
        })

    return pages_data


def chunk_documents(
    file_paths: list[str | Path],
    chunk_size: int = 700,
    chunk_overlap: int = 120,
) -> list[dict]:
    """將多份文件轉成帶有來源與頁碼標記的文字片段。"""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", "。", "；", " ", ""],
    )

    chunks = []
    for file_path in file_paths:
        path = Path(file_path)
        suffix = path.suffix.lower()

        if suffix == ".pdf":
            pages = extract_pdf_pages(path)
        elif suffix in {".txt", ".md"}:
            content = path.read_text(encoding="utf-8", errors="ignore").strip()
            pages = [{"source": path.name, "page": "1/1", "text": content}] if content else []
        else:
            # 其他格式（如 .pptx / .xlsx 或含大量圖表的規範）先略過或後續另寫專用解析器
            continue

        for page_item in pages:
            pieces = splitter.split_text(page_item["text"])
            for c_idx, piece in enumerate(pieces):
                cleaned = piece.strip()
                if not cleaned:
                    continue
                chunks.append({
                    "chunk_id": f"{page_item['source']}__p{page_item['page']}__c{c_idx}",
                    "source": page_item["source"],
                    "page": page_item["page"],
                    "text": cleaned,
                })

    return chunks


if __name__ == "__main__":
    sample_dir = Path("docs")
    if sample_dir.exists():
        pdf_files = list(sample_dir.glob("*.pdf"))
        result = chunk_documents(pdf_files)
        print(f"共切出 {len(result)} 個片段")
        if result:
            print("第一段範例：", result[0])
    else:
        print("尚未建立本機 docs/ 資料夾（已設為 .gitignore 忽略，不會上傳 GitHub）。")
