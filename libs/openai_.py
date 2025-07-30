import os
from enum import StrEnum
from pathlib import Path
from typing import Literal, NamedTuple

from dotenv import load_dotenv
from openai import OpenAI
from openai.lib.streaming.chat import ChatCompletionStream

load_dotenv(
    dotenv_path=Path(__file__).parent.parent / ".env",
    override=True,  # 覆蓋環境變數
)


def flush_print(stream: ChatCompletionStream) -> None:
    for chunk_event in stream:
        if chunk_event.type != "content.delta":
            continue
        print(chunk_event.delta, end="", flush=True)
    print()


CLIENT = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
)


class OpenaiModel(StrEnum):
    """ 模型列表 https://platform.openai.com/docs/pricing
    """
    GPT_4O = "gpt-4o"
    GPT_4O_MINI = "gpt-4o-mini"
    GPT_4_1 = "gpt-4.1"
    GPT_4_1_MINI = "gpt-4.1-mini"
    GPT_4_1_NANO = "gpt-4.1-nano"
    O3 = "o3"
    O4_MINI = "o4-mini"

    @property
    def is_thinking_model(self) -> bool:
        """ 是否為推理模型 """
        return self in {OpenaiModel.O3, OpenaiModel.O4_MINI}


class Prices(NamedTuple):
    """ 模型價格元組 (input, output), 成本用量查詢: https://platform.openai.com/usage
    """
    input: float  # 單位: USD per 1M tokens
    output: float  # 單位: USD per 1M tokens


MODEL_NAME_TO_PRICES_DICT = {
    OpenaiModel.GPT_4O: Prices(5.00, 20.00),
    OpenaiModel.GPT_4O_MINI: Prices(0.60, 2.40),
    OpenaiModel.GPT_4_1: Prices(2.00, 8.00),
    OpenaiModel.GPT_4_1_MINI: Prices(0.40, 1.60),
    OpenaiModel.GPT_4_1_NANO: Prices(0.10, 0.40),
    OpenaiModel.O3: Prices(2.00, 8.00),
    OpenaiModel.O4_MINI: Prices(1.10, 4.40),
}


if __name__ == '__main__':
    from pydantic import BaseModel

    class Person(BaseModel):
        name: str
        age: int
        sex:  Literal['male', 'female']

    model = (
        OpenaiModel.GPT_4_1_MINI
        # OpenaiModel.O4_MINI
    )
    # 使用 with 語句來正確處理 stream
    with CLIENT.beta.chat.completions.stream(
        seed=42,
        model=model.value,
        response_format=Person,
        # 推理模型不需要溫度參數
        **(
            dict() if model.is_thinking_model else
            dict(temperature=0.0)
        ),
        messages=[
            {
                "role": "user", "content": "小明今年18歲",
            }
        ],
    ) as stream:
        # 迭代串流回應並印出每個 chunk
        flush_print(stream)

        # 獲取最終解析的結果
        completion = stream.get_final_completion()
        if (person := completion.choices[0].message.parsed) is None:
            raise ValueError(
                f"Response parsing failed: {completion.choices[0].message.refusal}"
            )
        print(f"{person=}")
