import os
from pathlib import Path
from checker import check_engineering_item
from ingest import chunk_documents


def retrieve_relevant_chunks(chunks: list[dict], query: str, top_k: int = 5) -> list[dict]:
    """依查詢詞做簡易關鍵字計分檢索，挑出最相關的片段。"""
    cleaned_query = query
    for ch in ["？", "?", "！", "!", "，", ",", "。", "、"]:
        cleaned_query = cleaned_query.replace(ch, " ")

    terms = [t.strip() for t in cleaned_query.split() if len(t.strip()) >= 2]
    if not terms:
        return chunks[:top_k]

    scored = []
    for item in chunks:
        text = item.get("text", "")
        score = sum(text.count(term) for term in terms)
        if score > 0:
            scored.append((score, item))

    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [item for _, item in scored[:top_k]]


def run_check(
    question: str,
    docs_dir: str | Path = "docs",
    top_k: int = 5,
    api_key: str | None = None,
) -> str:
    """讀取指定資料夾文件、檢索相關片段並執行審查。"""
    target_dir = Path(docs_dir)
    if not target_dir.exists():
        return f"找不到資料夾 {target_dir}，請先建立並放入規範或 SOP 檔案（已列入 .gitignore，不會上傳 GitHub）。"

    file_paths = [p for p in target_dir.iterdir() if p.is_file()]
    if not file_paths:
        return f"{target_dir} 目前沒有可讀取的檔案，請先放入規範或 SOP。"

    chunks = chunk_documents(file_paths)
    matched_docs = retrieve_relevant_chunks(chunks, question, top_k=top_k)

    return check_engineering_item(
        query=question,
        docs=matched_docs,
        api_key=api_key,
    )


if __name__ == "__main__":
    sample_question = "若要提供 3D 檔案給非公司人員，事前與轉檔過程中要注意哪些步驟？"
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        print("請先設定環境變數 GEMINI_API_KEY 再執行審查。")
    else:
        print(run_check(sample_question, docs_dir="docs", api_key=key))
