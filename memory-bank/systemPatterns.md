# 系統設計模式與主要技術決策

本專案採用以 Vision AI 為核心的資料抽取與轉換流程。

- **設計模式**:
    - **ETL (Extract, Transform, Load)**:
        1.  **Extract**: 從 PDF 文件中提取影像（截圖）。
        2.  **Transform**: 利用 OpenAI Vision API 將影像中的非結構化表格轉換為結構化的 Pydantic 模型。
        3.  **Load**: 將結構化資料輸出為 Markdown 表格或其他所需格式。
    - **Pydantic-based Parsing**: 使用 Pydantic 模型作為 OpenAI Function Calling 的 `response_format`，確保 AI 回應的資料結構符合預期，並自動進行資料驗證。

- **技術決策**:
    - **OpenAI Vision API**: 作為核心辨識引擎，能夠理解影像內容並根據提示詞 (Prompt) 提取所需資訊。
    - **Pydantic**: 用於定義清晰、可驗證的資料結構，簡化 AI 回應的處理流程。
    - **Python**: 作為主要的開發語言，擁有豐富的函式庫支援（如 `Pillow` 用於影像處理，`python-dotenv` 用於環境變數管理）。
