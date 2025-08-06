# 點位手冊分析器

## 安裝
1. [下載 uv](https://docs.astral.sh/uv/getting-started/installation/)
2. 安裝依賴
    ```bash
    uv sync
    ```

## 使用
1. 修改 `.env.example` 檔案為 `.env`，並設定 `OPENAI_API_KEY`
2. 修改 `main.py` 中的:
    - `pdf_dir_path` 變數: 選擇要分析的 PDF 文件夾，位於 `/pdfs` 目錄中
    - `model` 變數: 選擇使用的 OpenAI 模型
3. 運行 `main.py`:
    ```bash
    uv run main.py
    ```
4. 分析結果將保存在 `/output` 目錄中

## 效果
- 檔案: `智慧型電錶點位.pdf`:
    - 模型: `o4-mini`
        - 結果: ⚠️大部分解析正確，但未解析 Maximum 相關點位數據
        - 耗時: 70 秒
        - 花費: 0.035 USD
    - 模型: `o3`
        - 結果: ✅解析正確
        - 耗時: 74 秒
        - 花費: 0.068 USD
- 檔案: `機櫃溫溼度手冊 SHM100 Series-operation manual.pdf`:
    - 模型: `o4-mini`
        - 結果: ✅解析正確
        - 耗時: 86 秒
        - 花費: 0.0483 USD
    - 模型: `o3`
        - 結果: ✅解析正確
        - 耗時: 142 秒
        - 花費: 0.080 USD
- 檔案: `UPS點位.pdf`:
    - 模型: `o4-mini`
        - 結果: ✅解析正確
        - 耗時: 24 秒
        - 花費: 0.043 USD
    - 模型: `o3`
        - 結果: ✅解析正確
        - 耗時: 196 秒
        - 花費: 0.118 USD
