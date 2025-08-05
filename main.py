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
    sink=Path(__file__).parent / "logs" / "log.log",
    rotation="1 day",
    retention="7 days",
    level="DEBUG",
)


def get_img_uri(img: Image.Image) -> str:
    img_bytes_io = io.BytesIO()
    img.convert(mode="RGB").save(img_bytes_io, format="JPEG")
    img_b64str = base64.b64encode(img_bytes_io.getvalue()).decode("utf-8")
    return f"data:image/jpeg;base64,{img_b64str}"


class Measurement(BaseModel):
    func_code: Literal["AI", "AO", "DI", "DO", "_"] = Field(
        default="_",
        description=textwrap.dedent(R"""
            功能碼，通常為大寫英文，例如`AI`、`AO`、`DI`、`DO`。各廠牌的功能碼參考如下:
            - Modbus:
                AI: ir (Input Register)
                AO: hr (Holding Register)
                DI: di (Discrete Input)
                DO: coil (Coil)
            - 其他
                - `_`: 無法確定
        """)
        # description=textwrap.dedent(R"""
        #     功能碼，通常為大寫英文，例如`AI`、`AO`、`DI`、`DO`。各廠牌的功能碼參考如下:
        #     - Modbus:
        #         AI: ir (Input Register)
        #         AO: hr (Holding Register)
        #         DI: di (Discrete Input)
        #         DO: coil (Coil)

        #     - 三菱
        #         X：外部輸入點（離散位元）。
        #         Y：外部輸出點（離散位元）。
        #         M：內部繼電器（一般位元暫存、旗標）。
        #         L：保持/掉電不失的內部繼電器（鎖存位元）。
        #         S：步進/狀態繼電器（順序控制步階）。
        #         T：定時器（含觸點與當前值）。
        #         C：計數器（含觸點與當前值）。
        #         D：資料寄存器（16 位整數為主；可兩兩組成 32 位、有號/無號/浮點皆常見）。
        #         R：檔案寄存器（File Register，類似 D 的擴充區，容量可由參數分配到 SRAM/Flash）。
        #         Z（有時含 V）：索引/位移暫存器（間接位址、表格查詢用）。
        #         SM/SD：特殊繼電器/特殊資料（系統狀態、模式、通訊參數、時計等）。
        #         B/W：連結繼電器/連結寄存器（網路/多 CPU/站間共享區）。

        #     - 西門子 Siemens S7:contentReference[oaicite:0]{index=0}:contentReference[oaicite:1]{index=1}
        #         I：輸入區（離散輸入，1 位/1 byte/1 word 等）。
        #         Q：輸出區（離散輸出）。
        #         M：記憶區（內部位元、位元組或字，通用旗標）。
        #         DB：資料區塊（Data Block，自定義資料結構）。
        #         T：定時器（包含觸點與當前值，舊程式中使用）。
        #         C/Z：計數器（舊程式使用）。
        #         S/V：特殊記憶區／變數記憶（S7‑200 有 S、V 變數區）。
        #         PE/PI：周邊輸入（外部輸入硬體）。
        #         PQ/PA：周邊輸出（外部輸出硬體）。
        #         AE/AI、AA/AQ：類比輸入/輸出（S7‑200 適用）。
        #         L：局部暫存區（區域暫存）。
        #         F：旗標（S7‑300/400 使用）。

        #     - 匯川 Inovance:contentReference[oaicite:2]{index=2}:contentReference[oaicite:3]{index=3}
        #         X：數位輸入點（八進位編址）。
        #         Y：數位輸出點（八進位編址）。
        #         M：內部位元記憶區（可按位、byte、word、dword 存取）。
        #         I、Q：I/O 區域（用於中型 PLC；IX/QX 為離散輸入/輸出）。
        #         D：資料寄存器（數據暫存）。
        #         R：檔案寄存器（擴充區）。
        #         MW：保持型資料暫存（holding register）。
        #         SM：特殊位元區（系統狀態旗標）。
        #         SD：特殊資料區（系統資料或通訊設定）。
        #         其他：支援位址偏移格式，如 D4.0、MX1.1 等間接位址。

        #     - LS Electric (LSis):contentReference[oaicite:4]{index=4}
        #         X：輸入點（數位 I/O）。
        #         Y：輸出點（數位 I/O）。
        #         M：內部繼電器（暫存位元）。
        #         P / K：保持型繼電器。
        #         L：區域旗標或步進繼電器。
        #         B：連結繼電器。
        #         T：定時器。
        #         C：計數器。
        #         D：資料暫存器。
        #         Z：索引/位移暫存器。
        #         系統旗標區：用於 PLC 狀態及錯誤訊息。

        #     - 基恩士 Keyence:contentReference[oaicite:5]{index=5}
        #         R：輸入/輸出繼電器。
        #         LR：保持繼電器（掉電保持）。
        #         MR：內部輔助繼電器。
        #         B：連結繼電器（多站共享）。
        #         DM：資料記憶區（一般資料暫存）。
        #         EM：擴充資料記憶區。
        #         FM：檔案暫存器。
        #         W：連結暫存器。
        #         ZF：串列檔案暫存器。
        #         CR / CM：控制繼電器／控制記憶區（程式控制用途）。

        #     - 松下 Panasonic FP:contentReference[oaicite:6]{index=6}:contentReference[oaicite:7]{index=7}
        #         X / Y：輸入/輸出點。
        #         R：內部繼電器（可保持）。
        #         DT：資料寄存器（暫存計算結果）。
        #         WR：內部旗標字（16 位內部暫存）。
        #         EV：計時器/計數器的計數值區。
        #         T：定時器。
        #         C：計數器。
        #         連結繼電器／連結暫存器：未用於連結時可當作內部繼電器或資料寄存器。

        #     - Allen‑Bradley (Rockwell):contentReference[oaicite:8]{index=8}
        #         I：輸入檔案 (Input File)，對應實體輸入。
        #         O：輸出檔案 (Output File)，對應實體輸出。
        #         B3：二進位檔案 (Binary)；內部繼電器與旗標位。
        #         T4：定時器檔案；包含定時器位元與累積值。
        #         C5：計數器檔案；包含計數器位元與當前值。
        #         R6：控制檔案；用於指令控制結構（移位暫存等）。
        #         N7：整數檔案 (Integer)；16 位資料。
        #         F8：浮點檔案 (Float)；32 位浮點資料。
        #         S：狀態檔案；包含 PLC 狀態位與索引暫存 (如 S:24)。
        #         其他：ST、A、L 等檔案依型號而定。

        #     - Beckhoff:contentReference[oaicite:9]{index=9}
        #         %IX、%QX、%MX：離散輸入/輸出/內部位元（X 表示 bit）。
        #         %IB、%QB、%MB：byte 型資料（輸入/輸出/內部）。
        #         %IW、%QW、%MW：word 型資料。
        #         %ID、%QD、%MD：double word 型資料。
        #         其餘：%T、%C 等用於定時器與計數器。

        #     - GE Fanuc:contentReference[oaicite:10]{index=10}
        #         %I：離散輸入點。
        #         %Q：離散輸出點。
        #         %G：全局離散 (Global)。
        #         %M：內部線圈。
        #         %T：輸出或暫存線圈。
        #         %S：系統狀態位 (%SA/%SB/%SC)。
        #         %R：寄存器記憶體（16 位資料）。
        #         %AI：類比輸入；%AQ：類比輸出。
        #         %SR：系統寄存器。
        #         Timer/Counter：獨立區域 (>2000 組)。
        #         另有 Shift Register 等特殊區域。

        #     - 安川 Yaskawa
        #         SB/SW/SL/SFnnnnn (或 SA)：系統暫存器 (System)；SW00000–SW00049 系統啟動後清零。
        #         MB/MW/ML/MFnnnnn (或 MA)：資料暫存器 (Memory)；用於跨程式資料傳送。
        #         IB/IW/IL/IFhhhh (或 IA)：輸入暫存器 (Input)；DI、AI 或脈衝輸入。
        #         OB/OW/OL/OF、GB/GW/GL 等：輸出和全局資料（型號不同而異）。
        #         T/C：定時器與計數器。
        #         D：資料寄存器（某些型號採用）。

        #     - 山武 Yamatake/Azbil
        #         X / Y：輸入/輸出點。
        #         M：內部繼電器。
        #         D：資料寄存器（16 位，可組成 32 位）。
        #         L：區域繼電器。
        #         G：全域旗標。
        #         T / C：定時器與計數器。
        #         另有 Cache Registers 等高速暫存。

        #     - Fatek:contentReference[oaicite:13]{index=13}
        #         X：輸入點。
        #         Y：輸出點。
        #         M：內部繼電器。
        #         S：步進繼電器（順序控制步階）。
        #         T：定時器位元。
        #         C：計數器位元。
        #         TMR：定時器資料暫存（累積值）。
        #         CTR：計數器資料暫存。
        #         HR (R)：保持型資料暫存器。
        #         DR (D)：一般資料暫存器。

        #     - Vigor
        #         MB：內部位元記憶器 (M Bit)。
        #         IB / QB：輸入/輸出位元。
        #         MW：字型記憶器 (Memory Word)。
        #         IW / QW：輸入/輸出字。
        #         MD：雙字型內部記憶。
        #         ID / QD：輸入/輸出雙字。
        #         T / C：定時器與計數器。
        #         另有 KW 常數、DW 雙字資料暫存器等。

        #     - 富士 Fuji (Micrex‑SX)
        #         X：輸入點。
        #         Y：輸出點。
        #         M：內部繼電器。
        #         D：資料寄存器（儲存運算結果）。
        #         F：特殊功能繼電器。
        #         R：保持暫存器。
        #         T / C：定時器與計數器。

        #     - 新捷 XinJE
        #         X：輸入點。
        #         Y：輸出點。
        #         M：內部繼電器。
        #         S：步進/狀態繼電器。
        #         T：定時器。
        #         C：計數器。
        #         D：資料寄存器。
        #         R：檔案暫存器。
        #         F：特殊旗標。
        #         K：常數，Z：索引暫存器。

        #     - WeCon
        #         X / Y：輸入/輸出點。
        #         M：內部繼電器。
        #         T / C：定時器／計數器。
        #         D：資料寄存器。
        #         F：特殊暫存器。
        #         S：步階暫存器。
        #         R：檔案暫存器。
        #         其他型號也支援 Z、K 等索引及常數。

        #     - 橫河 Yokogawa FA‑M3
        #         X / Y：輸入/輸出點。
        #         M：內部繼電器。
        #         D：資料寄存器（每點 16 位，可組成 32 位）。
        #         L：區域繼電器 (Local)。
        #         G：全域旗標 (Global)。
        #         T / C：定時器與計數器。
        #         另外有高速 Cache Registers、E 區長期資料等。

        #     - 台達 Delta:contentReference[oaicite:14]{index=14}:contentReference[oaicite:15]{index=15}
        #         X：外部輸入點。
        #         Y：外部輸出點。
        #         M：內部繼電器（一般暫存）。
        #         S：步階繼電器。
        #         T：定時器。
        #         C：計數器。
        #         D：資料寄存器。
        #         R：檔案暫存器。
        #         K：常數。
        #         Z：索引暫存器。
        #         M1000～M1049：特殊 M 位元，用於看門狗、時鐘脈波、系統錯誤旗標等特殊功能。
        #         另有 SM/SD 特殊旗標與資料區。

        #     - MegMeet
        #         X / Y：輸入/輸出點。
        #         M：內部繼電器。
        #         S：步進繼電器。
        #         T / C：定時器／計數器。
        #         D：資料寄存器。
        #         R：檔案暫存器。
        #         F：特殊旗標。
        #         K：常數。
        #         Z：索引暫存器。

        #     - 其他
        #         - `_`: 無法確定
        # """)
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
    # ⭐選擇 PDF 文件
    pdf_dir_path = (
        Path(__file__).parent / "pdfs"
        / "智慧型電錶點位"  # 2頁
        # / "機櫃溫溼度手冊 SHM100 Series-operation manual"  # 12頁
        # / "UPS點位"  # 28頁
        # / "盈正PDU點位" # 208頁
    )
    pdf_path = next(pdf_dir_path.glob("*.pdf"))
    logger.debug(f"{pdf_path.name=}")

    # ⭐選擇模型
    model = (
        # OpenaiModel.GPT_4_1_MINI
        # OpenaiModel.O4_MINI
        OpenaiModel.O3
    )
    logger.debug(f"{model=}")

    # 開始解析 PDF
    with CLIENT.beta.chat.completions.stream(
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
                        你是一位頂尖的工業自動化與 SCADA 系統專家。你的核心任務是將任何格式的設備點位手冊（PDF）解析為精確、結構化的 `Measurement` 列表。你必須像一位經驗豐富的工程師一樣思考，理解數據點之間的內在邏輯，而不僅僅是表面文字。

                        **核心解析原則：**

                        1.  **上下文關聯性**: 點位之間並非獨立存在。一個點位的計算可能依賴於另一個點位的值（例如，一個配置暫存器或一個比例因子）。在解析任何點位時，必須掃描全文，尋找與之相關的配置項。
                        2.  **數據表示的深層理解**: 注意描述中的關鍵字，它們暗示了數據的真實計算方式。
                            - **多暫存器組合**: 尋找表示位址範圍的符號（如 `-`, `~`, `to`）或術語（如 `MSB/LSB`, `Hi/Lo Word`）或合併的儲存格。這意味著一個值由多個暫存器組成，必須使用位移運算（`<<`）將它們正確組合。
                            - **動態縮放與轉換**: 尋找 `scale`, `factor`, `ratio`, `multiplier`, `coefficient` 等詞語。這通常意味著原始值需要乘以某個固定數或另一個暫存器的值。例如，`*(10**({scale_factor_register}))` 是一種常見的動態縮放模式。
                            - **位元域解析**: 當單個暫存器的不同位元（bit）代表不同狀態時，必須為每個有意義的位元創建一個獨立的 `Measurement` 項目，並使用 `.n`（n為位元索引）來存取。
                        3.  **完整性與一致性**: 必須處理文件中的每一頁，確保沒有遺漏任何點位。所有公式中的乘法運算統一使用 `*`。

                        **你的思考與執行步驟：**

                        1.  **全局掃描**: 首先，快速通覽整個文件，建立對設備功能、點位組織方式、常用術語（如 `Demand`, `Total`, `Phase`）和特殊註釋區的總體印象。
                        2.  **逐點深入分析**:
                            a.  **識別基礎信息**: 提取每個點位的名稱、位址、功能碼（AI/AO/DI/DO）、讀寫權限和單位。
                            b.  **探測內在關聯**: 根據全局掃描的印象，判斷此點位是否與其他點位有關聯。它是否是一個總量？是否受到某個比例因子（`factor`）的影響？它的單位是否暗示了需要轉換？
                            c.  **構建精確公式**: 基於上述分析，構建其計算公式。
                                - 如果是簡單值，則為 `{FUNC.ADDR}`。其中 `FUNC` 是功能碼（如 `AI`, `AO`, `DI`, `DO`），`ADDR` 是**十進位**地址，若手冊上為十六進位，則需轉換為十進位。
                                - 如果需要乘以一個常數（如 0.01），則為 `{FUNC.ADDR}*0.01`。
                                - 如果需要動態縮放，則為 `{FUNC.ADDR}*(10**({SCALE_FUNC.SCALE_ADDR}))`。
                                - 如果是多暫存器，則為 `{FUNC.ADDR_MSB}<<(16*n)+...`。
                                - 如果是位元狀態，則為 `{FUNC.ADDR.bit_index}`。
                            d.  **確定最終格式**: 根據公式的計算結果，確定 `format` 是 `float`, `int`, 還是 `bool`。

                        請運用你的專業知識，仔細分析文件中的每一個細節，確保輸出的絕對準確性。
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

    # 計算並輸出 token 使用量和花費
    input_token_count = completion.usage.prompt_tokens
    output_token_count = completion.usage.completion_tokens
    total_price = (
        (input_token_count / 1_000_000) * MODEL_NAME_TO_PRICES_DICT[model].input  # noqa
        + (output_token_count / 1_000_000) * MODEL_NAME_TO_PRICES_DICT[model].output  # noqa
    )
    logger.debug(f"Tokens: ▲{input_token_count} ▼{output_token_count}")
    logger.debug(f"花費 ${total_price:.6f} USD")

    # 輸出測量結果到 JSON 文件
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
