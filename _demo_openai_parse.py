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
    address: str = Field(
        ...,
        description="點位的通訊地址，例如 '1001' 或 '1007-1010'",
    )
    # address: int = Field(
    #     ...,
    #     # description="點位的通訊地址，例如 '1001' 或 '1007-1010'",
    #     le=65535,
    #     ge=0,
    # )
    # func_code : Literal["coil","di","ir","hr","D","無法確定"] = Field(
    #     default="_", # `_` 代表未確定
    #     description="點位的功能碼，分別代表線圈 (coil)、離散輸入 (di)、輸入暫存器 (ir)、保持暫存器 (hr) 或數字輸入 (D)",
    #     _="""
    #     ir: AI (Input Register)
    #     hr: AO (Holding Register)
    #     di: DI (Discrete Input)
    #     coil: DO (Coil)
    #     """
    # )
    # reason: str = Field(
    #     default="",
    #     description="點位的功能碼無法確定的原因，例如「無法從手冊中找到對應的功能碼」",
    # )
    description: str
    access_mode: Literal["R", "W", "R/W"] = Field(
        ...,
        description="點位的讀寫權限 (Read/Write)",
    )
    unit: str
    format: Literal["float", "int", "bool"] = Field(
        ...,
        description="經過formula計算後的**輸出**數值形式",
    )
    formula: str = Field(
        ...,
        description=textwrap.dedent("""\
            計算公式，需要參考一個點位(或以上)的原始資料進行計算，例如:
            - `X1001`: 直接使用點位1001的原始資料
            - `X1001*0.001`: 將點位1001的原始資料乘以0.001
            - `X1001*(10**X2000)`: 將點位1001的原始資料乘以10的點位2000的原始資料次方
            - `(X1007<<(16*3))+(X1008<<(16*2))+(X1009<<(16*1))+X1010`: 二進制位移運算
            - `(X1001&0x0F)+((X1001&0xF0)>>4)*10+((X1001&0xF00)>>8)*100+((X1001&0xF000)>>12)*1000`: BCD格式
            - `X1038&0b0001`: 根據Bit位計算布林值
        """).strip(),
    )


class Measurements(BaseModel):
    measurement_list: list[Measurement]


if __name__ == "__main__":
    model = (
        # OpenaiModel.GPT_4_1_MINI
        OpenaiModel.O4_MINI
        # OpenaiModel.O3
    )
    logger.debug(f"{model=}")
    pdf_dir_path = (
        Path(__file__).parent / "pdfs"
        # / "智慧型電錶點位" # 2頁
        # / "機櫃溫溼度手冊 SHM100 Series-operation manual"  # 12頁
        / "UPS點位"  # 28頁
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
                        2.  **欄位對應**:
                            - `address`: 填入點位的通訊地址。如果一個測量值由多個連續的暫存器組成，請使用破折號 `-` 連接，例如 `1007-1010`。
                            - `description`: 填入點位的描述。
                            - `access_mode`: 根據「R/W」欄位填入 `R` (唯讀)、`W` (唯寫) 或 `R/W` (可讀寫)。
                            - `unit`: 填入單位。
                            - `format`: 根據計算後的輸出數值，填入 `float`、`int` 或 `bool`。
                            - `formula`: 填入計算公式。
                        3.  **多暫存器組合**: 當一個測量值由多個連續的暫存器組成時（例如 `Σwatt hour` 由 `X1007` 到 `X1010` 組成），你必須使用位移運算 `(X_high<<(16*n)) + ... + X_low` 將它們組合成一個完整的 64 位元數值。
                        4.  **位元拆分 (最重要)**: 當一個暫存器（如 `X1038`）的不同位元 (bit) 代表不同的獨立狀態時（如 `Relay status H1`, `H2`），你**必須**為每一個狀態建立一個獨立的 `Measurement` 項目。
                            - **範例**:
                                - `Relay status H1` 的公式應為 `X1038&0b0001`
                                - `Relay status H2` 的公式應為 `X1038&0b0010`
                        5.  **公式統一**: 計算公式中的乘法請統一使用 `*` 運算子，例如 `X1005*0.001`，而不是 `X1005/1000`。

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
