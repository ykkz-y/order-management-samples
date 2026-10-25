using OrderManagement.Web.Models;
using OrderManagement.Web.Repositories;
using SmartSql;

namespace OrderManagement.Web.Services;

public class OrderService
{
    /// <summary>消費税率</summary>
    private const decimal TaxRate = 0.10m;

    private readonly ISqlMapper _sqlMapper;
    private readonly OrderRepository _orders;

    public OrderService(ISqlMapper sqlMapper, OrderRepository orders)
    {
        _sqlMapper = sqlMapper;
        _orders = orders;
    }

    public async Task<PagedResult<Order>> SearchAsync(OrderSearchCondition condition) => new()
    {
        Items = await _orders.SearchAsync(condition),
        TotalCount = await _orders.CountAsync(condition),
        Page = condition.Page,
        PageSize = condition.PageSize,
    };

    /// <summary>受注ヘッダと明細を取得する</summary>
    public async Task<Order?> GetByIdAsync(int orderId)
    {
        var order = await _orders.GetByIdAsync(orderId);
        if (order != null)
        {
            order.Details = (await _orders.GetDetailsAsync(orderId)).ToList();
        }
        return order;
    }

    public async Task<DashboardViewModel> GetDashboardAsync()
    {
        var today = DateTime.Today;
        return new DashboardViewModel
        {
            Summary = await _orders.GetDashboardSummaryAsync(new DateTime(today.Year, today.Month, 1)),
            RecentOrders = await _orders.GetRecentAsync(),
        };
    }

    /// <summary>受注を登録する（ヘッダと明細を 1 トランザクションで登録）</summary>
    /// <returns>採番された受注ID</returns>
    public async Task<int> CreateAsync(OrderFormModel form)
    {
        var order = BuildOrder(form);
        await InTransactionAsync(async () =>
        {
            order.OrderId = await _orders.InsertAsync(order);
            await InsertDetailsAsync(order);
        });
        return order.OrderId;
    }

    /// <summary>受注を変更する（明細は全件入れ替え）</summary>
    public async Task UpdateAsync(OrderFormModel form)
    {
        var order = BuildOrder(form);
        await InTransactionAsync(async () =>
        {
            if (await _orders.UpdateAsync(order) == 0)
            {
                throw new ConcurrencyException();
            }
            await _orders.DeleteDetailsAsync(order.OrderId);
            await InsertDetailsAsync(order);
        });
    }

    public Task ShipAsync(int orderId, int version) => ChangeStatusAsync(orderId, version, OrderStatus.Shipped);

    public Task CancelAsync(int orderId, int version) => ChangeStatusAsync(orderId, version, OrderStatus.Cancelled);

    private async Task ChangeStatusAsync(int orderId, int version, int status)
    {
        if (await _orders.UpdateStatusAsync(orderId, version, status) == 0)
        {
            throw new ConcurrencyException();
        }
    }

    private async Task InsertDetailsAsync(Order order)
    {
        foreach (var detail in order.Details)
        {
            detail.OrderId = order.OrderId;
            await _orders.InsertDetailAsync(detail);
        }
    }

    /// <summary>入力内容から受注エンティティを組み立て、金額を計算する</summary>
    private static Order BuildOrder(OrderFormModel form)
    {
        var details = form.Details
            .Where(d => d.ProductId.HasValue)
            .Select((d, index) => new OrderDetail
            {
                RowNo = index + 1,
                ProductId = d.ProductId!.Value,
                UnitPrice = d.UnitPrice,
                Quantity = d.Quantity,
                Amount = d.UnitPrice * d.Quantity,
            })
            .ToList();
        if (details.Count == 0)
        {
            throw new BusinessException("明細を1行以上入力してください。");
        }

        var subTotal = details.Sum(d => d.Amount);
        var taxAmount = Math.Floor(subTotal * TaxRate);
        return new Order
        {
            OrderId = form.OrderId,
            Version = form.Version,
            OrderDate = form.OrderDate!.Value,
            CustomerId = form.CustomerId!.Value,
            Status = OrderStatus.Received,
            SubTotal = subTotal,
            TaxAmount = taxAmount,
            TotalAmount = subTotal + taxAmount,
            Remarks = form.Remarks,
            Details = details,
        };
    }

    /// <summary>
    /// 処理をトランザクション内で実行する。BeginTransaction 以降、同じ ISqlMapper 経由の
    /// SQL は同一セッション（接続）で実行され、例外発生時はすべてロールバックされる。
    /// </summary>
    private async Task InTransactionAsync(Func<Task> action)
    {
        _sqlMapper.BeginTransaction();
        try
        {
            await action();
            _sqlMapper.CommitTransaction();
        }
        catch
        {
            _sqlMapper.RollbackTransaction();
            throw;
        }
    }
}
