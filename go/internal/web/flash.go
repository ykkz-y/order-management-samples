package web

import (
	"encoding/base64"
	"encoding/json"
	"net/http"
)

// flash はリダイレクト先の画面に 1 回だけ表示するメッセージ。
// Go の標準ライブラリにはセッションが無いため、Cookie に入れて受け渡す。
type flash struct {
	Message string `json:"m,omitempty"` // 処理結果（緑）
	Error   string `json:"e,omitempty"` // エラー（赤）
}

const flashCookie = "flash"

func setFlash(w http.ResponseWriter, f flash) {
	value, _ := json.Marshal(f)
	http.SetCookie(w, &http.Cookie{
		Name:     flashCookie,
		Value:    base64.RawURLEncoding.EncodeToString(value),
		Path:     "/",
		HttpOnly: true,
		SameSite: http.SameSiteLaxMode,
	})
}

// takeFlash はメッセージを取り出し、Cookie を削除する。
func takeFlash(w http.ResponseWriter, r *http.Request) flash {
	var f flash
	cookie, err := r.Cookie(flashCookie)
	if err != nil {
		return f
	}
	http.SetCookie(w, &http.Cookie{Name: flashCookie, Path: "/", MaxAge: -1})

	if value, err := base64.RawURLEncoding.DecodeString(cookie.Value); err == nil {
		_ = json.Unmarshal(value, &f)
	}
	return f
}
