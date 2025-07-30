# 技術棧、開發工具與環境設定

- **程式語言**: Python 3.12
- **主要函式庫**:
    - `openai`: 用於與 OpenAI API 互動。
    - `instructor`: 透過 `CLIENT.beta.chat.completions.stream` 搭配 `response_format` 參數，實現從模型回應直接解析為 Pydantic 物件。
    - `pydantic`: 用於資料模型定義與驗證，是結構化輸出的核心。
    - `pillow`: 用於影像處理，例如將圖片轉換為 `data:image/jpeg;base64` URI。
    - `python-dotenv`: 用於從 `.env` 檔案載入環境變數 (API Keys)。
    - `uv`: 用於 Python 套件管理。
- **AI 模型**:
    - 腳本中定義了多種模型，包括 `gpt-4o`, `gpt-4o-mini`, `o3`, `o4-mini` 等。
    - `_demo_openai_parse.py` 目前設定使用 `OpenaiModel.O3` 進行 PDF 內容解析。
    - 具備 `is_thinking_model` 屬性來區分模型類型，並調整 API 參數。
- **開發環境**:
    - **OS**: Windows 10
    - **IDE**: Visual Studio Code
    - **終端機**: Powershell
- **版本控制**: Git (搭配 `.gitignore`)
