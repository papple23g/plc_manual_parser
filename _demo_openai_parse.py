import base64
import datetime
import io
import json
import textwrap
from pathlib import Path
from typing import Literal

from openai.lib.streaming.chat import ChatCompletionStream
from PIL import Image
from pydantic import BaseModel, Field

from libs.openai_ import CLIENT, OpenaiModel


def get_img_uri(img: Image.Image) -> str:
    img_bytes_io = io.BytesIO()
    img.convert("RGB").save(img_bytes_io, format="JPEG")
    img_b64str = base64.b64encode(img_bytes_io.getvalue()).decode("utf-8")
    return f"data:image/jpeg;base64,{img_b64str}"


def flush_print(stream: ChatCompletionStream) -> None:
    for chunk_event in stream:
        if chunk_event.type != "content.delta":
            continue
        print(chunk_event.delta, end="", flush=True)
    print()


class Measurement(BaseModel):
    description: str
    unit: str
    format: Literal["float", "int", "bool"] = Field(
        ..., description=textwrap.dedent("""\
            經過formula計算後的**輸出**數值形式，如:
            - `float`：浮點數
            - `int`: 整數
            - `bool`: 布林值
        """).strip(),
    )
    formula: str = Field(
        ..., description=textwrap.dedent("""\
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
        # OpenaiModel.O4_MINI
        OpenaiModel.O3
    )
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
            [{
                "role": "system",
                "content": textwrap.dedent("""\
                    你是一位細心且專業的資料工程師。你的任務是根據使用者提供的點位手冊圖片，精確地將內容轉換為結構化的測量點位列表。

                    請嚴格遵守以下規則：

                    1.  **完整性**: 確保手冊中提到的每一個測量點都被轉換，不能遺漏。
                    2.  **多暫存器組合**: 當一個測量值由多個連續的暫存器組成時（例如 `Σwatt hour` 由 `X1007` 到 `X1010` 組成），你必須使用位移運算 `(X_high<<(16*n)) + ... + X_low` 將它們組合成一個完整的 64 位元數值。
                    3.  **位元拆分 (最重要)**: 當一個暫存器（如 `X1038`）的不同位元 (bit) 代表不同的獨立狀態時（如 `Relay status H1`, `H2`, `H3`），你**必須**為每一個狀態建立一個獨立的 `Measurement` 項目。
                        - **範例**:
                            - `Relay status H1` 的公式應為 `X1038 & 0b0001`
                            - `Relay status H2` 的公式應為 `X1038 & 0b0010`
                            - `Digital input 1` 的公式應為 `X1039 & 0b0001`
                    4.  **格式精確**: `format` 欄位請嚴格使用 `float`、`int` 或 `bool`。
                    5.  **公式統一**: 計算公式中的乘法請統一使用 `*` 運算子，例如 `X1005 * 0.001`，而不是 `X1005 / 1000`。
                    6.  **布林公式**: 對於布林類型的測量點，其 `formula` **不應**包含 `bool()` 函數包裝。

                    請仔細分析圖片中的每一個細節，特別是備註和特殊計算說明，以確保輸出的準確性。
                """).strip()
            }]
            # # 相關頁面資訊: 縮圖、內嵌圖片、文字
            # + [
            #     {
            #         "role": "user", "content": [
            #             {"type": "text", "text": thumbnail_img_path.name},
            #             {
            #                 "type": "image_url",
            #                 "image_url": {"url": get_img_uri(img=thumbnail_img), "detail": "high"},
            #             },
            #         ],
            #     }
            #     for thumbnail_img_path in [
            #         Path(__file__).parent / "pdfs/智慧型電錶點位/page_1.png",
            #         Path(__file__).parent / "pdfs/智慧型電錶點位/page_2.png",
            #     ]
            #     for thumbnail_img in [Image.open(thumbnail_img_path)]
            # ]

            # PDF
            + [
                {
                    "role": "user", "content": [
                        {
                            "type": "file", "file": {
                                "filename": page_pdf_path.name,
                                "file_data": f"data:application/pdf;base64,{base64.b64encode(page_pdf_path.read_bytes()).decode()}",
                            },
                        }
                        for page_pdf_path in [
                            Path(__file__).parent /
                            "pdfs/智慧型電錶點位/智慧型電錶點位.pdf",
                        ]
                    ],
                }
            ]

        ),
    ) as stream:
        # 迭代串流回應並印出每個 chunk
        flush_print(stream)

        # 獲取最終解析的結果
        completion = stream.get_final_completion()
        if (measurements := completion.choices[0].message.parsed) is None:
            raise ValueError(
                f"Response parsing failed: {completion.choices[0].message.refusal}"
            )
        now_dt_str = f"{datetime.datetime.now():%y%m%d_%H%M%S}"
        output_measurements_json_path = (
            Path(__file__).parent / "outputs"
            / f"{now_dt_str}_{model.value}_measurements.json"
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
