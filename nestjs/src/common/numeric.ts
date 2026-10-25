import type { ValueTransformer } from 'typeorm';

/**
 * numeric 型の列を number で扱うための変換。
 * PostgreSQL のドライバ（pg）は桁あふれを避けるため numeric を文字列で返す。
 * このサンプルの金額は整数で、number の安全な範囲に収まる。
 */
export const numeric: ValueTransformer = {
  to: (value: number | null | undefined) => value,
  from: (value: string | null) => (value === null ? null : Number(value)),
};
