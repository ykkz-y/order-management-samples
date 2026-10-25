// Package service は業務ロジック・トランザクション・排他制御を受け持つ。
package service

// BusinessError は画面にメッセージを表示して利用者に再操作を促す業務エラー。
type BusinessError struct {
	Message string
}

func (e *BusinessError) Error() string {
	return e.Message
}

// ErrConcurrency は楽観的排他制御エラー（他の利用者が先に更新・削除した）。
var ErrConcurrency = &BusinessError{
	Message: "他の利用者によってデータが更新または削除されています。最新の内容を確認してからやり直してください。",
}

// checkUpdated は UPDATE の更新件数が 0 なら排他エラーにする。
func checkUpdated(updated int64, err error) error {
	if err != nil {
		return err
	}
	if updated == 0 {
		return ErrConcurrency
	}
	return nil
}
