import base64
import datetime
import io
import json
import textwrap
from pathlib import Path
from typing import Literal

from loguru import logger
from PIL import Image
from pydantic import BaseModel, Field

from libs.openai_ import CLIENT, MODEL_NAME_TO_PRICES_DICT, OpenaiModel, flush_print

logger.add(
    Path(__file__).parent / "logs" / "log.log",
    rotation="1 day",
    retention="7 days",
    level="DEBUG",
)


def get_img_uri(img: Image.Image) -> str:
    img_bytes_io = io.BytesIO()
    img.convert("RGB").save(img_bytes_io, format="JPEG")
    img_b64str = base64.b64encode(img_bytes_io.getvalue()).decode("utf-8")
    return f"data:image/jpeg;base64,{img_b64str}"


class Measurement(BaseModel):
    func_code: Literal[
        "AI",
        "AO",
        "DI",
        "DO",
        "_",
    ] = Field(
        default="_",
        description=textwrap.dedent("""\
            點位的功能碼，不同廠牌有不同的功能碼:
            - Modbus:
                - AI: ir (Input Register)
                - AO: hr (Holding Register)
                - DI: di (Discrete Input)
                - DO: coil (Coil)
            - 其他
                - `_`: 無法確定
        """)
    )
    reason: str = Field(
        default="",
        description="點位的功能碼無法確定的原因。只有在 `func_code` 為 `_` 時才有值",
    )
    description: str = Field(
        ...,
        description="名稱或描述. 盡量與手冊上的一致",
    )
    access_mode: Literal["R", "W", "R/W"] = Field(
        ...,
        description="點位的讀寫權限 (Read/Write)",
    )
    unit: str = Field(
        ...,
        description="單位. 盡量與手冊上的一致",
    )
    format: Literal["float", "int", "bool"] = Field(
        ...,
        description="經過formula計算後的**輸出**數值形式",
    )
    formula: str = Field(
        ...,
        description=textwrap.dedent("""\
            計算公式，需要參考一個點位(或以上)的原始資料進行計算例如:
            - 基本存取：
                - `{AO.1001}` → 使用功能碼 AO（Holding Register）、位址 1001 的原始資料
                - `{AO.1001.3}` → 使用功能碼 AO 位址 1001 的原始資料的 bit3（第3位，從0開始）
            - 單一值運算：
                - `{AO.1001}*0.001` → 對來源值乘以 0.001
                - `{AI.2001}+10` → 對來源值加 10
            - 多暫存器組合：
                - `{AO.1007}<<(16*3)+{AO.1008}<<(16*2)+{AO.1009}<<(16*1)+{AO.1010}` → 依高位在前（big-endian）順序合併 4 個暫存器為 64 位數值
            - BCD 格式解析：
                - `{AO.1001}&0x0F+(({AO.1001}&0xF0)>>4)*10+(({AO.1001}&0xF00)>>8)*100+(({AO.1001}&0xF000)>>12)*1000`
            - 位元邏輯運算：
                - `{DO.1038}&0b0001` → 判斷 bit0 狀態
                - `({DI.2000}|{DI.2001})!=0` → 多位元 OR 判斷
            - 條件縮放（動態 scale）：
                - `{AO.1001}*(0.1 if {AO.14}==1 else 1.0)` → 依暫存器 14 的值決定縮放倍率
            規則：
                1. `func_code` 必須在大括號中顯示。
                2. 地址必為十進位。
                3. 位元用 `.n` 表示（n 為 0-based）。
                4. 位移運算必用 `<<` 或 `>>` 並明確乘以位元數（例如 `16*3`）。
                5. 所有運算符使用 Python 標準語法（+ - * / << >> & | ^）。
        """).strip(),
    )


class Measurements(BaseModel):
    measurement_list: list[Measurement]


if __name__ == "__main__":
    model = (
        # OpenaiModel.GPT_4_1_MINI
        # OpenaiModel.O4_MINI
        OpenaiModel.O3
    )
    logger.debug(f"{model=}")
    pdf_dir_path = (
        Path(__file__).parent / "pdfs"
        / "智慧型電錶點位"  # 2頁
        # / "機櫃溫溼度手冊 SHM100 Series-operation manual"  # 12頁
        # / "UPS點位"  # 28頁
        # / "盈正PDU點位" # 208頁
    )
    pdf_path = next(pdf_dir_path.glob("*.pdf"))
    with CLIENT.beta.chat.completions.stream(
        seed=42,
        model=model.value,
        response_format=Measurements,
        # 推理模型不需要溫度參數
        **(
            dict() if model.is_thinking_model else
            dict(temperature=0.0)
        ),
        messages=(
            # 系統提詞
            [
                {
                    "role": "system",
                    "content": textwrap.dedent("""\
                        你是一位細心且專業的資料工程師。你的任務是根據使用者提供的**多頁**點位手冊文件，精確地將內容轉換為結構化的測量點位列表。

                        請嚴格遵守以下規則：

                        1.  **處理所有頁面**: 你必須處理 PDF 文件中的**每一頁**，確保所有點位都被完整解析，不能遺漏任何頁面的內容。
                        2.  **多暫存器組合**: 當一個測量值由多個連續的暫存器組成時（例如 `Σwatt hour` 由 `{AI.1007}` 到 `{AI.1010}` 組成，你必須使用位移運算 `{AO.1007}<<(16*3)+{AO.1008}<<(16*2)+{AO.1009}<<(16*1+{AO.1010}` 將它們組合成一個完整的 64 位元數值。
                        3.  **位元拆分 (最重要)**: 當一個暫存器（如 `{DO.1038}`）的不同位元 (bit) 代表不同的獨立狀態時（如 `Relay status H1`, `H2`），你**必須**為每一個狀態建立一個獨立的 `Measurement` 項目。
                            - **範例**:
                                - `Relay status H1` 的公式應為 `{DO.1038.0}`
                                - `Relay status H2` 的公式應為 `{DO.1038.1}`
                        4.  **公式統一**: 計算公式中的乘法請統一使用 `*` 運算子，例如 `{AI.1005}*0.001`，而不是 `{AI.1005}/1000`。

                        請仔細分析文件中的每一個細節，特別是表格、備註和特殊計算說明，以確保輸出的準確性。
                    """).strip()
                },
                # PDF 文件內容
                {
                    "role": "user", "content": [{"type": "file", "file": {
                        "filename": pdf_path.name,
                        "file_data": f"data:application/pdf;base64,{base64.b64encode(pdf_path.read_bytes()).decode()}",
                    }}]
                }
            ]
        ),
        stream_options={"include_usage": True},
    ) as stream:
        # 迭代串流回應並印出每個 chunk
        flush_print(stream)

    # 獲取最終解析的結果
    completion = stream.get_final_completion()
    if (measurements := completion.choices[0].message.parsed) is None:
        raise ValueError(
            f"Response parsing failed: {completion.choices[0].message.refusal}"
        )
    if completion.usage is None:
        raise ValueError("Usage data not found in the response.")

    input_token_count = completion.usage.prompt_tokens
    output_token_count = completion.usage.completion_tokens
    total_price = (
        (input_token_count / 1_000_000) * MODEL_NAME_TO_PRICES_DICT[model].input  # noqa
        + (output_token_count / 1_000_000) * MODEL_NAME_TO_PRICES_DICT[model].output  # noqa
    )
    logger.debug(f"Tokens: ▲{input_token_count} ▼{output_token_count}")
    logger.debug(f"花費 ${total_price:.6f} USD")
    now_dt_str = f"{datetime.datetime.now():%y%m%d_%H%M%S}"
    output_measurements_json_path = (
        Path(__file__).parent / "outputs"
        / f"{now_dt_str}_{pdf_path.stem}_{model.value.replace('-', '')}_measurements.json"
    )
    output_measurements_json_path.parent.mkdir(parents=True, exist_ok=True)
    output_measurements_json_path.write_text(
        json.dumps(
            [
                measurement.model_dump(mode="json")
                for measurement in measurements.measurement_list
            ],
            ensure_ascii=False,
            indent=4,
        ),
        encoding="utf-8",
    )
