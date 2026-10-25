using System.ComponentModel.DataAnnotations;

namespace OrderManagement.Web.Models;

/// <summary>受注ステータス</summary>
public static class OrderStatus
{
    public const int Received = 0;
    public const int Shipped = 1;
    public const int Cancelled = 9;

    public static readonly IReadOnlyDictionary<int, string> Names = new Dictionary<int, string>
    {
        [Received] = "受注",
        [Shipped] = "出荷済",
        [Cancelled] = "キャンセル",
    };

    public static string GetName(int status) => Names.TryGetValue(status, out var name) ? name : "不明";
}

/// <summary>受注（ヘッダ）。顧客コード・顧客名は顧客マスタとの結合結果</summary>
public class Order
{
    public int OrderId { get; set; }

    [Display(Name = "受注番号")]
    public string OrderNo { get; set; } = "";

    [Display(Name = "受注日")]
    public DateTime OrderDate { get; set; }

    public int CustomerId { get; set; }

    [Display(Name = "顧客コード")]
    public string CustomerCode { get; set; } = "";

    [Display(Name = "顧客名")]
    public string CustomerName { get; set; } = "";

    [Display(Name = "ステータス")]
    public int Status { get; set; }

    [Display(Name = "小計")]
    public decimal SubTotal { get; set; }

    [Display(Name = "消費税")]
    public decimal TaxAmount { get; set; }

    [Display(Name = "合計金額")]
    public decimal TotalAmount { get; set; }

    [Display(Name = "備考")]
    public string? Remarks { get; set; }

    public int Version { get; set; }

    [Display(Name = "登録日時")]
    public DateTime CreatedAt { get; set; }

    [Display(Name = "更新日時")]
    public DateTime UpdatedAt { get; set; }

    public List<OrderDetail> Details { get; set; } = new();

    public string StatusName => OrderStatus.GetName(Status);

    public bool CanEdit => Status == OrderStatus.Received;
}

/// <summary>受注明細。商品コード・商品名は商品マスタとの結合結果</summary>
public class OrderDetail
{
    public int OrderId { get; set; }
    public int RowNo { get; set; }
    public int ProductId { get; set; }
    public string ProductCode { get; set; } = "";
    public string ProductName { get; set; } = "";
    public decimal UnitPrice { get; set; }
    public int Quantity { get; set; }
    public decimal Amount { get; set; }
}

/// <summary>トップ画面の集計値</summary>
public class DashboardSummary
{
    public int MonthlyOrderCount { get; set; }
    public decimal MonthlyTotalAmount { get; set; }
    public int UnshippedCount { get; set; }
    public int CustomerCount { get; set; }
    public int ProductCount { get; set; }
}
