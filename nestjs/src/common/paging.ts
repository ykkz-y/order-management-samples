import type { ObjectLiteral, SelectQueryBuilder } from 'typeorm';

/** 一覧画面の 1 ページあたりの件数 */
export const PAGE_SIZE = 10;

/** 一覧の 1 ページ分の検索結果 */
export class Page<T> {
  constructor(
    readonly items: T[],
    readonly total: number, // 条件に合う全件数
    readonly number: number, // 表示しているページ（1 始まり）
  ) {}

  get lastPage(): number {
    return Math.max(1, Math.ceil(this.total / PAGE_SIZE));
  }
  get hasPrev(): boolean {
    return this.number > 1;
  }
  get hasNext(): boolean {
    return this.number < this.lastPage;
  }
  get firstItem(): number {
    return this.items.length === 0 ? 0 : (this.number - 1) * PAGE_SIZE + 1;
  }
  get lastItem(): number {
    return (this.number - 1) * PAGE_SIZE + this.items.length;
  }
  get pageNumbers(): number[] {
    return Array.from({ length: this.lastPage }, (_, i) => i + 1);
  }
}

/** 件数を数えてからページを確定し、そのページの行を取得する */
export async function paginate<T extends ObjectLiteral>(
  query: SelectQueryBuilder<T>,
  page: number,
): Promise<Page<T>> {
  const total = await query.getCount();
  const lastPage = Math.max(1, Math.ceil(total / PAGE_SIZE));
  const number = Math.min(Math.max(page, 1), lastPage);
  const items = await query
    .offset((number - 1) * PAGE_SIZE)
    .limit(PAGE_SIZE)
    .getMany();
  return new Page(items, total, number);
}
