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
                    請附圖的點位說明書內容生成測量點位列表，包含每個點位的描述、單位、數值格式和計算公式。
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
