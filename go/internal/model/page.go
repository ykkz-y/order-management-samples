package model

// PageSize は一覧画面の 1 ページあたりの件数。
const PageSize = 10

// Page は一覧の 1 ページ分の検索結果。
type Page[T any] struct {
	Items  []T
	Total  int // 条件に合う全件数
	Number int // 表示しているページ（1 始まり）
}

// ClampPage は要求されたページ番号を 1 ～ 最終ページ の範囲に収める。
func ClampPage(page, total int) int {
	last := lastPage(total)
	if page > last {
		page = last
	}
	if page < 1 {
		page = 1
	}
	return page
}

func lastPage(total int) int {
	return max(1, (total+PageSize-1)/PageSize)
}

// Offset は SQL の OFFSET に指定する値。
func Offset(page int) int {
	return (page - 1) * PageSize
}

func (p Page[T]) LastPage() int { return lastPage(p.Total) }
func (p Page[T]) HasPrev() bool { return p.Number > 1 }
func (p Page[T]) HasNext() bool { return p.Number < p.LastPage() }
func (p Page[T]) Prev() int     { return p.Number - 1 }
func (p Page[T]) Next() int     { return p.Number + 1 }

// FirstItem は表示している先頭の件番号（1 始まり）。
func (p Page[T]) FirstItem() int {
	if len(p.Items) == 0 {
		return 0
	}
	return Offset(p.Number) + 1
}

// LastItem は表示している末尾の件番号。
func (p Page[T]) LastItem() int {
	return Offset(p.Number) + len(p.Items)
}

// PageNumbers はページャに並べるページ番号の一覧。
func (p Page[T]) PageNumbers() []int {
	numbers := make([]int, p.LastPage())
	for i := range numbers {
		numbers[i] = i + 1
	}
	return numbers
}
