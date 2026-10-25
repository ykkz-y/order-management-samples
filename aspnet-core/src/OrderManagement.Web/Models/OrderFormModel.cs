using System.ComponentModel.DataAnnotations;

namespace OrderManagement.Web.Models;

/// <summary>受注登録・変更画面の入力内容</summary>
public class OrderFormModel
{
    public int OrderId { get; set; }

    public string? OrderNo { get; set; }

    public int Version { get; set; }

    [Display(Name = "受注日")]
    [Required(ErrorMessage = "{0}を入力してください。")]
    [DataType(DataType.Date)]
    public DateTime? OrderDate { get; set; }

    [Display(Name = "顧客")]
    [Required(ErrorMessage = "{0}を選択してください。")]
    public int? CustomerId { get; set; }

    [Display(Name = "備考")]
    [StringLength(500, ErrorMessage = "{0}は{1}文字以内で入力してください。")]
    public string? Remarks { get; set; }

    public List<OrderDetailFormModel> Details { get; set; } = new();

    public bool IsNew => OrderId == 0;
}

public class OrderDetailFormModel
{
    [Display(Name = "商品")]
    public int? ProductId { get; set; }

    [Display(Name = "単価")]
    [Range(0, 99999999, ErrorMessage = "{0}は{1}～{2}の範囲で入力してください。")]
    public decimal UnitPrice { get; set; }

    [Display(Name = "数量")]
    [Range(1, 9999, ErrorMessage = "{0}は{1}～{2}の範囲で入力してください。")]
    public int Quantity { get; set; } = 1;
}
