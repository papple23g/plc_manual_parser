# 當前開發階段與進行中的模組

- **當前階段**: 初步開發與驗證 (Proof of Concept)

- **進行中的模組**: `_demo_openai_parse.py`

- **當前任務**:
    1.  **分析 `mapping_table.md` 的正確性**:
        - 將 `_demo_openai_parse.py` 的執行結果與 `pdfs/智慧型電錶點位/mapping_table.md` 的預期輸出進行比對。
        - 找出兩者之間的差異，特別是在「數值格式 (Format)」和「計算公式 (Formula)」欄位。
    2.  **修正 `_demo_openai_parse.py`**:
        - 調整 Pydantic 模型 (`Measurement`) 的定義，使其能更精確地捕捉手冊中的規則。
        - 優化 OpenAI API 的系統提示詞 (System Prompt)，以引導模型產生更準確的輸出。
        - 處理手冊中較複雜的規則，例如 BCD 格式轉換、位元運算 (bit-wise operations) 等。
