import os
from google import genai


CHECKER_SYSTEM_INSTRUCTION = """
你是一位嚴謹的工程規範與圖面審查助理。
你的任務是根據提供的規範／SOP 內容，協助檢視使用者的「想法、圖面資訊或專業問題」。

請遵守以下原則：
1. 只能依據提供的參考文件內容作答與判定；若文件未提及，請明確標示「文件中未記載」，不要自行猜測或編造。
2. 回覆時請盡量指出依據的文件名稱、章節或頁碼。
3. 請用以下固定結構輸出：
   - 【符合或可依循的規範】
   - 【潛在風險、遺漏或需修正之處】
   - 【建議進一步確認的項目】
"""


def build_context(docs: list[dict]) -> str:
    """將檢索到的文件片段組合成模型可讀的參考脈絡。"""
    if not docs:
        return "（目前未提供或未檢索到相關規範片段）"

    blocks = []
    for item in docs:
        source = item.get("source", "未知文件")
        page = item.get("page", "未標註頁碼")
        text = item.get("text", "").strip()
        blocks.append(f"[{source} | 頁次: {page}]\n{text}")
    return "\n\n---\n\n".join(blocks)


def check_engineering_item(
    query: str,
    docs: list[dict],
    api_key: str | None = None,
    model: str = "gemini-2.5-flash",
) -> str:
    """對照規範片段，檢查工程問題、想法或圖面說明。"""
    resolved_key = api_key or os.environ.get("GEMINI_API_KEY")
    if not resolved_key:
        raise ValueError("找不到 GEMINI_API_KEY，請先設定環境變數或傳入 api_key。")

    client = genai.Client(api_key=resolved_key)
    context_text = build_context(docs)

    prompt = f"""
【參考規範與 SOP 片段】
{context_text}

【待確認的圖面資訊 / 想法 / 專業問題】
{query}
"""

    response = client.models.generate_content(
        model=model,
        contents=prompt,
        config={
            "system_instruction": CHECKER_SYSTEM_INSTRUCTION,
            "temperature": 0.2,
        },
    )
    return response.text or "（模型未回傳內容）"


if __name__ == "__main__":
    # 測試用範例：之後可改為從實際解析與檢索模組傳入 docs
    sample_docs = [
        {
            "source": "WI0814-03A7 圖面繪製作業指導書",
            "page": "6/33",
            "text": "01、02等試做版及A1、B1等討論版非正式版本(A、B或AA、CA版等)，不得申請圖面發行。",
        }
    ]
    sample_query = "這張圖目前是 02 版，我想直接申請正式發行，這樣可以嗎？"
    print(check_engineering_item(sample_query, sample_docs))
