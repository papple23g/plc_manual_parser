import base64
import io
import os
import textwrap
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI
from PIL import Image
from pydantic import BaseModel, Field

load_dotenv(
    dotenv_path=Path(__file__).parent / ".env",
    override=True,  # 覆蓋環境變數
)


def get_img_uri(img: Image.Image) -> str:
    img_bytes_io = io.BytesIO()
    img.convert("RGB").save(img_bytes_io, format="JPEG")
    img_b64str = base64.b64encode(img_bytes_io.getvalue()).decode("utf-8")
    return f"data:image/jpeg;base64,{img_b64str}"

CLIENT = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
)


class Measurement(BaseModel):
    description:str
    unit:str 
    format:str= Field(
        ...,
        description=textwrap.dedent("""\
            數值形式，如:
            - `###.##`、`##.###`、...：浮點數
            - `int`: 整數
            - `bool`: 布林值
        """).strip(),
        pattern=r"^(int|float|bool|#+\.?#+|#+)$",
    )
    formula:str = Field(
        ...,
        description=textwrap.dedent("""\
            計算公式，需要參考一個點位(或以上)的原始資料進行計算，例如:
            - `X1001`: 直接使用點位1001的原始資料
            - `X1001*0.001`: 將點位1001的原始資料乘以0.001
            - `X1001*(10**X2000)`: 將點位1001的原始資料乘以10的點位2000的原始資料次方
            - `(X1007<<(16*3)) + (X1008<<(16*2)) + (X1009<<(16*1)) + X1010`: 二進制位移運算
            - `(X1001&0x0F) + ((X1001&0xF0)>>4)*10 + ((X1001&0xF00)>>8)*100 + ((X1001&0xF000)>>12)*1000`: BCD格式
            - `bool(X1038 & 0b0001)`: 根據Bit位計算布林值
        """).strip(),
    )

class Measurements(BaseModel):
    measurement_list: list[Measurement] 


if __name__ == "__main__":
    openai_response = CLIENT.beta.chat.completions.parse(
        seed=42,
        model=(
            # "gpt-4.1-mini"
            "o4-mini"
        ),
        response_format=Measurements,
        # # 推理模型不需要溫度參數
        # **(
        #     dict() if model_str.is_thinking_model else
        #     dict(temperature=0.0)
        # ),
        # temperature=0.0,
        messages=(
            # 系統提詞
            [{
                "role": "system",
                "content": textwrap.dedent("""\
                    你是一位細心且專業的資料工程師。你的任務是根據使用者提供的點位手冊圖片，精確地將內容轉換為結構化的測量點位列表。

                    請嚴格遵守以下規則：

                    1.  **完整性**: 確保手冊中提到的每一個測量點都被轉換，不能遺漏。
                    2.  **多暫存器組合**: 當一個測量值由多個連續的暫存器組成時（例如 `Σwatt hour` 由 `X1007` 到 `X1010` 組成），你必須使用位移運算 `(X_high<<(16*n)) + ... + X_low` 將它們組合成一個完整的 64 位元數值。
                    3.  **位元拆分 (最重要)**: 當一個暫存器（如 `X1038`）的不同位元 (bit) 代表不同的獨立狀態時（如 `Relay status H1`, `H2`, `H3`），你**必須**為每一個狀態建立一個獨立的 `Measurement` 項目。
                        - **範例**:
                            - `Relay status H1` 的公式應為 `bool(X1038 & 0b0001)`
                            - `Relay status H2` 的公式應為 `bool(X1038 & 0b0010)`
                            - `Digital input 1` 的公式應為 `bool(X1039 & 0b0001)`
                    4.  **格式精確**: `format` 欄位請盡量使用手冊中的原始描述文字，例如 `###.##`、`integer`、`True/False`。
                    5.  **公式統一**: 計算公式中的乘法請統一使用 `*` 運算子，例如 `X1005 * 0.001`，而不是 `X1005 / 1000`。

                    請仔細分析圖片中的每一個細節，特別是備註和特殊計算說明，以確保輸出的準確性。
                """).strip()
            }]
            # 相關頁面資訊: 縮圖、內嵌圖片、文字
            + [
                {
                "role": "user", "content": [
                    {"type": "text", "text": thumbnail_img_path.name},
                    {
                        "type": "image_url",
                        "image_url": {"url": get_img_uri(img=thumbnail_img), "detail": "high"},
                    },
                ],
            }
                for thumbnail_img_path in [
                    Path(__file__).parent / "pdfs/智慧型電錶點位/page_1.png",
                    Path(__file__).parent / "pdfs/智慧型電錶點位/page_2.png",
                ]
                for thumbnail_img in [Image.open(thumbnail_img_path)]
            ]
        ),
    )
    response_message = openai_response.choices[0].message
    measurements = response_message.parsed
    if measurements is None:
        raise ValueError(
            f"Response parsing failed: {response_message.refusal}"
        )
    for measurement in measurements.measurement_list:
        print(f"描述: {measurement.description}")
        print(f"單位: {measurement.unit}")
        print(f"數值格式: {measurement.format}")
        print(f"計算公式: {measurement.formula}")
        print("-" * 40)
