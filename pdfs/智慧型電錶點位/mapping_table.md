| Description         | Unit | Format  | Formula                                                            |
| ------------------- | ---- | ------- | -------------------------------------------------------------- |
| Σvoltage            | V    | float   | `X1000 * (10**X2000)`                                          |
| Σcurrent            | A    | float   | `X1001 * (10**X2001)`                                          |
| Σwatt               | W    | float   | `X1002 * (10**X2002)`                                          |
| Σvar                | Var  | float   | `X1003 * (10**X2002)`                                          |
| ΣVA                 | VA   | float   | `X1004 * (10**X2002)`                                          |
| ΣPF                 | COSθ | float   | `X1005 * 0.001`                                                |
| Frequency           | Hz   | float   | `X1006 * 0.01`                                                 |
| Σwatt hour          | Wh   | int     | `(X1007<<(16*3)) + (X1008<<(16*2)) + (X1009<<(16*1)) + X1010`  |
| Σvar hour           | VarH | int     | `(X1011<<(16*3)) + (X1012<<(16*2)) + (X1013<<(16*1)) + X1014`  |
| Σdemand watt        | W    | float   | `X1015 * (10**X2002)`                                          |
| V (R‑S) Voltage     | V    | float   | `X1016 * (10**X2000)`                                          |
| V (S‑T) Voltage     | V    | float   | `X1017 * (10**X2000)`                                          |
| V (T‑R) Voltage     | V    | float   | `X1018 * (10**X2000)`                                          |
| V (R‑N) Voltage     | V    | float   | `X1019 * (10**X2000)`                                          |
| V (S‑N) Voltage     | V    | float   | `X1020 * (10**X2000)`                                          |
| V (T‑N) Voltage     | V    | float   | `X1021 * (10**X2000)`                                          |
| I (R) Current       | A    | float   | `X1022 * (10**X2001)`                                          |
| I (S) Current       | A    | float   | `X1023 * (10**X2001)`                                          |
| I (T) Current       | A    | float   | `X1024 * (10**X2001)`                                          |
| Neutral Current     | A    | float   | `X1025 * (10**X2001)`                                          |
| W (R)               | W    | float   | `X1026 * (10**X2002)`                                          |
| W (S)               | W    | float   | `X1027 * (10**X2002)`                                          |
| W (T)               | W    | float   | `X1028 * (10**X2002)`                                          |
| Var (R)             | Var  | float   | `X1029 * (10**X2002)`                                          |
| Var (S)             | Var  | float   | `X1030 * (10**X2002)`                                          |
| Var (T)             | Var  | float   | `X1031 * (10**X2002)`                                          |
| VA (R)              | VA   | float   | `X1032 * (10**X2002)`                                          |
| VA (S)              | VA   | float   | `X1033 * (10**X2002)`                                          |
| VA (T)              | VA   | float   | `X1034 * (10**X2002)`                                          |
| PF (R)              | COSθ | float   | `X1035 * 0.001`                                                |
| PF (S)              | COSθ | float   | `X1036 * 0.001`                                                |
| PF (T)              | COSθ | float   | `X1037 * 0.001`                                                |
| Relay status H1     | bool | bool    | `X1038 & 0b0001`        |
| Relay status H2     | bool | bool    | `X1038 & 0b0010`        |
| Relay status H3     | bool | bool    | `X1038 & 0b0100`        |
| Digital input 1     | bool | bool    | `X1039 & 0b0001`        |
| Digital input 2     | bool | bool    | `X1039 & 0b0010`        |
| Digital input 3     | bool | bool    | `X1039 & 0b0100`        |