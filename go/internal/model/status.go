package model

// OrderStatus は受注ステータス。
type OrderStatus int

const (
	StatusReceived  OrderStatus = 0 // 受注
	StatusShipped   OrderStatus = 1 // 出荷済
	StatusCancelled OrderStatus = 9 // キャンセル
)

// OrderStatuses は画面の選択肢に並べる順のステータス一覧。
var OrderStatuses = []OrderStatus{StatusReceived, StatusShipped, StatusCancelled}

// Valid は定義済みのステータスかどうか。
func (s OrderStatus) Valid() bool {
	return s == StatusReceived || s == StatusShipped || s == StatusCancelled
}

// Label は画面に表示する名称。
func (s OrderStatus) Label() string {
	switch s {
	case StatusReceived:
		return "受注"
	case StatusShipped:
		return "出荷済"
	case StatusCancelled:
		return "キャンセル"
	}
	return ""
}

// BadgeClass は一覧・詳細画面のバッジの色（Bootstrap のクラス）。
func (s OrderStatus) BadgeClass() string {
	switch s {
	case StatusReceived:
		return "text-bg-primary"
	case StatusShipped:
		return "text-bg-success"
	}
	return "text-bg-secondary"
}
