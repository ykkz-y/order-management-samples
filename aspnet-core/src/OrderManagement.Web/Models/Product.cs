using System.ComponentModel.DataAnnotations;

namespace OrderManagement.Web.Models;

/// <summary>商品マスタ</summary>
public class Product
{
    public int ProductId { get; set; }

    [Display(Name = "商品コード")]
    [Required(ErrorMessage = "{0}を入力してください。")]
    [RegularExpression("^[0-9A-Za-z]{1,10}$", ErrorMessage = "{0}は半角英数字10文字以内で入力してください。")]
    public string ProductCode { get; set; } = "";

    [Display(Name = "商品名")]
    [Required(ErrorMessage = "{0}を入力してください。")]
    [StringLength(100, ErrorMessage = "{0}は{1}文字以内で入力してください。")]
    public string ProductName { get; set; } = "";

    [Display(Name = "カテゴリ")]
    [StringLength(50, ErrorMessage = "{0}は{1}文字以内で入力してください。")]
    public string? Category { get; set; }

    [Display(Name = "単価")]
    [Required(ErrorMessage = "{0}を入力してください。")]
    [Range(0, 99999999, ErrorMessage = "{0}は{1}～{2}の範囲で入力してください。")]
    public decimal UnitPrice { get; set; }

    /// <summary>楽観的排他制御用のバージョン番号</summary>
    public int Version { get; set; }

    [Display(Name = "登録日時")]
    public DateTime CreatedAt { get; set; }

    [Display(Name = "更新日時")]
    public DateTime UpdatedAt { get; set; }
}
