import os
from enum import StrEnum
from pathlib import Path
from typing import NamedTuple

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(
    dotenv_path=Path(__file__).parent.parent / ".env",
    override=True,  # 覆蓋環境變數
)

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
    """ 模型價格元組 (input, output) """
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
