const pad = (n: number) => String(n).padStart(2, '0');

/** yyyy-MM-dd（ローカル時刻） */
export function formatDate(date: Date): string {
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}`;
}

/** yyyy/MM/dd HH:mm（ローカル時刻） */
export function formatDateTime(date: Date): string {
  return `${formatDate(date).replaceAll('-', '/')} ${pad(date.getHours())}:${pad(date.getMinutes())}`;
}
