# 當前開發階段與進行中的模組

- **當前階段**: 初步開發與驗證 (Proof of Concept)

- **進行中的模組**:
    - `_demo_openai_parse.py`: 核心腳本，負責讀取 PDF 點位手冊，並使用 OpenAI API 將其內容結構化。
    - `libs/openai_.py`: 提供了與 OpenAI API 互動的輔助工具，如模型枚舉和 Client 實例。

- **當前任務**:
    1.  **驗證與優化 PDF 解析流程**:
        - 執行 `_demo_openai_parse.py`，使用 `OpenaiModel.O3` 模型直接解析 `pdfs/智慧型電錶點位/智慧型電錶點位.pdf`。
        - 分析 `outputs/` 目錄中生成的 JSON 檔案，評估其準確性與完整性。
    2.  **完善 Prompt Engineering**:
        - 根據輸出結果，持續優化 `_demo_openai_parse.py` 中的系統提示詞 (System Prompt)。
        - 確保模型能正確處理複雜規則，如多暫存器組合（位移運算）和單一暫存器內的位元拆分（位元遮罩）。
    3.  **探索不同模型的表現**:
        - 比較 `o3`, `o4-mini`, `gpt-4o-mini` 等不同模型在點位解析任務上的成本與效益。
        - 評估是否需要針對不同手冊類型（如 UPS、PDU）調整模型或提示詞。
