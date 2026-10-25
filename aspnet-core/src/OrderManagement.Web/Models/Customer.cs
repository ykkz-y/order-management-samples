using System.ComponentModel.DataAnnotations;

namespace OrderManagement.Web.Models;

/// <summary>顧客マスタ</summary>
public class Customer
{
    public int CustomerId { get; set; }

    [Display(Name = "顧客コード")]
    [Required(ErrorMessage = "{0}を入力してください。")]
    [RegularExpression("^[0-9A-Za-z]{1,10}$", ErrorMessage = "{0}は半角英数字10文字以内で入力してください。")]
    public string CustomerCode { get; set; } = "";

    [Display(Name = "顧客名")]
    [Required(ErrorMessage = "{0}を入力してください。")]
    [StringLength(100, ErrorMessage = "{0}は{1}文字以内で入力してください。")]
    public string CustomerName { get; set; } = "";

    [Display(Name = "顧客名カナ")]
    [StringLength(100, ErrorMessage = "{0}は{1}文字以内で入力してください。")]
    public string? CustomerKana { get; set; }

    [Display(Name = "郵便番号")]
    [RegularExpression(@"^\d{3}-\d{4}$", ErrorMessage = "{0}は 123-4567 の形式で入力してください。")]
    public string? PostalCode { get; set; }

    [Display(Name = "住所")]
    [StringLength(200, ErrorMessage = "{0}は{1}文字以内で入力してください。")]
    public string? Address { get; set; }

    [Display(Name = "電話番号")]
    [RegularExpression(@"^[0-9\-]{1,20}$", ErrorMessage = "{0}は半角数字とハイフンで入力してください。")]
    public string? Tel { get; set; }

    [Display(Name = "メールアドレス")]
    [EmailAddress(ErrorMessage = "{0}の形式が正しくありません。")]
    [StringLength(100, ErrorMessage = "{0}は{1}文字以内で入力してください。")]
    public string? Email { get; set; }

    /// <summary>楽観的排他制御用のバージョン番号</summary>
    public int Version { get; set; }

    [Display(Name = "登録日時")]
    public DateTime CreatedAt { get; set; }

    [Display(Name = "更新日時")]
    public DateTime UpdatedAt { get; set; }
}
