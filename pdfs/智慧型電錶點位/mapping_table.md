| Description         | Unit | Format  | Formula                                                            |
| ------------------- | ---- | ------- | -------------------------------------------------------------- |
| Σvoltage            | V    | ###.##  | `X1000 * (10**X2000)`                                          |
| Σcurrent            | A    | ###.##  | `X1001 * (10**X2001)`                                          |
| Σwatt               | W    | ###.##  | `X1002 * (10**X2002)`                                          |
| Σvar                | Var  | ###.##  | `X1003 * (10**X2002)`                                          |
| ΣVA                 | VA   | ###.##  | `X1004 * (10**X2002)`                                          |
| ΣPF                 | COSθ | ###.##  | `X1005 * 0.001`                                                |
| Frequency           | Hz   | ###.##  | `X1006 * 0.01`                                                 |
| Σwatt hour          | Wh   | integer | `(X1007<<(16*3)) + (X1008<<(16*2)) + (X1009<<(16*1)) + X1010`  |
| Σvar hour           | VarH | integer | `(X1011<<(16*3)) + (X1012<<(16*2)) + (X1013<<(16*1)) + X1014`  |
| Σdemand watt        | W    | ###.##  | `X1015 * (10**X2002)`                                          |
| V (R‑S) Voltage     | V    | ###.##  | `X1016 * (10**X2000)`                                          |
| V (S‑T) Voltage     | V    | ###.##  | `X1017 * (10**X2000)`                                          |
| V (T‑R) Voltage     | V    | ###.##  | `X1018 * (10**X2000)`                                          |
| V (R‑N) Voltage     | V    | ###.##  | `X1019 * (10**X2000)`                                          |
| V (S‑N) Voltage     | V    | ###.##  | `X1020 * (10**X2000)`                                          |
| V (T‑N) Voltage     | V    | ###.##  | `X1021 * (10**X2000)`                                          |
| I (R) Current       | A    | ###.##  | `X1022 * (10**X2001)`                                          |
| I (S) Current       | A    | ###.##  | `X1023 * (10**X2001)`                                          |
| I (T) Current       | A    | ###.##  | `X1024 * (10**X2001)`                                          |
| Neutral Current     | A    | ###.##  | `X1025 * (10**X2001)`                                          |
| W (R)               | W    | ###.##  | `X1026 * (10**X2002)`                                          |
| W (S)               | W    | ###.##  | `X1027 * (10**X2002)`                                          |
| W (T)               | W    | ###.##  | `X1028 * (10**X2002)`                                          |
| Var (R)             | Var  | ###.##  | `X1029 * (10**X2002)`                                          |
| Var (S)             | Var  | ###.##  | `X1030 * (10**X2002)`                                          |
| Var (T)             | Var  | ###.##  | `X1031 * (10**X2002)`                                          |
| VA (R)              | VA   | ###.##  | `X1032 * (10**X2002)`                                          |
| VA (S)              | VA   | ###.##  | `X1033 * (10**X2002)`                                          |
| VA (T)              | VA   | ###.##  | `X1034 * (10**X2002)`                                          |
| PF (R)              | COSθ | ###.##  | `X1035 * 0.001`                                                |
| PF (S)              | COSθ | ###.##  | `X1036 * 0.001`                                                |
| PF (T)              | COSθ | ###.##  | `X1037 * 0.001`                                                |
| Relay status H1     | bool | True/False | `bool(X1038 & 0b0001)`        |
| Relay status H2     | bool | True/False | `bool(X1038 & 0b0010)`        |
| Relay status H3     | bool | True/False | `bool(X1038 & 0b0100)`        |
| Digital input 1     | bool | True/False | `bool(X1039 & 0b0001)`        |
| Digital input 2     | bool | True/False | `bool(X1039 & 0b0010)`        |
| Digital input 3     | bool | True/False | `bool(X1039 & 0b0100)`        |