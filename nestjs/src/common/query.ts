// 一覧画面の検索条件（クエリ文字列）の取り出し。不正な値は「指定なし」として扱う

export function queryString(value: unknown): string {
  return typeof value === 'string' ? value.trim() : '';
}

export function queryInt(value: unknown): number | undefined {
  const text = queryString(value);
  return /^\d+$/.test(text) ? Number(text) : undefined;
}

/** yyyy-MM-dd 形式の日付 */
export function queryDate(value: unknown): string {
  const text = queryString(value);
  const date = new Date(`${text}T00:00:00Z`);
  return /^\d{4}-\d{2}-\d{2}$/.test(text) &&
    !isNaN(date.getTime()) &&
    date.toISOString().startsWith(text)
    ? text
    : '';
}

/** LIKE 検索で % や _ を文字として扱うためのエスケープ */
export function escapeLike(value: string): string {
  return value.replace(/[\\%_]/g, (c) => `\\${c}`);
}
