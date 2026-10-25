namespace OrderManagement.Web.Services;

/// <summary>画面にメッセージを表示して利用者に再操作を促す業務エラー</summary>
public class BusinessException : Exception
{
    public BusinessException(string message) : base(message)
    {
    }
}

/// <summary>楽観的排他制御エラー（他の利用者が先に更新・削除した）</summary>
public class ConcurrencyException : BusinessException
{
    public ConcurrencyException()
        : base("他の利用者によってデータが更新または削除されています。最新の内容を確認してからやり直してください。")
    {
    }
}
