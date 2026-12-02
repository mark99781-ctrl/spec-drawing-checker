# Spec & Drawing Checker

工程規範、SOP 與圖面審查輔助工具。透過切分內部作業指導書與標準文件，對照待確認的設計想法、圖面資訊或工程問題，輸出結構化檢查意見。

## 專案結構

```text
spec-drawing-checker/
├── .gitignore          # 排除金鑰、本機規範/圖面文件與快取
├── requirements.txt    # 必要 Python 套件清單
├── README.md           # 專案說明與使用方式
└── src/
    ├── ingest.py       # 讀取 PDF / 文字檔並切分為帶來源頁碼的片段
    ├── checker.py      # 呼叫 Gemini API 進行規範對照與審查輸出
    └── main.py         # 串接讀檔、檢索與審查的執行入口
