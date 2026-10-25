using System.ComponentModel.DataAnnotations;

namespace OrderManagement.Web.Models;

/// <summary>ページング付き検索条件の基底クラス</summary>
public abstract class PagingCondition
{
    private int _page = 1;

    public int Page
    {
        get => _page;
        set => _page = Math.Max(1, value);
    }

    public int PageSize => 10;

    /// <summary>SqlMap の OFFSET 句に渡す読み飛ばし件数</summary>
    public int Offset => (Page - 1) * PageSize;
}

public class CustomerSearchCondition : PagingCondition
{
    [Display(Name = "顧客コード")]
    public string? CustomerCode { get; set; }

    [Display(Name = "顧客名・カナ")]
    public string? CustomerName { get; set; }
}

public class ProductSearchCondition : PagingCondition
{
    [Display(Name = "商品コード")]
    public string? ProductCode { get; set; }

    [Display(Name = "商品名")]
    public string? ProductName { get; set; }

    [Display(Name = "カテゴリ")]
    public string? Category { get; set; }
}

public class OrderSearchCondition : PagingCondition
{
    [Display(Name = "受注番号")]
    public string? OrderNo { get; set; }

    [Display(Name = "顧客")]
    public int? CustomerId { get; set; }

    [Display(Name = "受注日（開始）")]
    [DataType(DataType.Date)]
    public DateTime? OrderDateFrom { get; set; }

    [Display(Name = "受注日（終了）")]
    [DataType(DataType.Date)]
    public DateTime? OrderDateTo { get; set; }

    [Display(Name = "ステータス")]
    public int? Status { get; set; }
}

/// <summary>ページャ部分ビューが参照するページ情報</summary>
public interface IPagedResult
{
    int TotalCount { get; }
    int Page { get; }
    int PageSize { get; }
    int TotalPages { get; }
}

public class PagedResult<T> : IPagedResult
{
    public IList<T> Items { get; set; } = new List<T>();
    public int TotalCount { get; set; }
    public int Page { get; set; }
    public int PageSize { get; set; }
    public int TotalPages => (int)Math.Ceiling(TotalCount / (double)PageSize);
}

/// <summary>一覧画面のビューモデル（検索条件＋検索結果）</summary>
public class SearchViewModel<TCondition, TItem>
{
    public required TCondition Condition { get; set; }
    public required PagedResult<TItem> Result { get; set; }
}

public class DashboardViewModel
{
    public required DashboardSummary Summary { get; set; }
    public required IList<Order> RecentOrders { get; set; }
}
