/** 画面にメッセージを表示して利用者に再操作を促す業務エラー */
export class BusinessException extends Error {}

/** 楽観的排他制御エラー（他の利用者が先に更新・削除した） */
export class ConcurrencyException extends BusinessException {
  constructor() {
    super(
      '他の利用者によってデータが更新または削除されています。最新の内容を確認してからやり直してください。',
    );
  }
}
