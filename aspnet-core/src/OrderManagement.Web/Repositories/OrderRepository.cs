using OrderManagement.Web.Models;
using SmartSql;

namespace OrderManagement.Web.Repositories;

/// <summary>受注のデータアクセス（SqlMaps/Order.xml）</summary>
public class OrderRepository : RepositoryBase
{
    public OrderRepository(ISqlMapper sqlMapper) : base(sqlMapper)
    {
    }

    protected override string Scope => "Order";

    public Task<IList<Order>> SearchAsync(OrderSearchCondition condition) =>
        SqlMapper.QueryAsync<Order>(Statement("Search", condition));

    public Task<int> CountAsync(OrderSearchCondition condition) =>
        SqlMapper.ExecuteScalarAsync<int>(Statement("Count", condition));

    public Task<Order?> GetByIdAsync(int orderId) =>
        SqlMapper.QuerySingleAsync<Order?>(Statement("GetById", new { OrderId = orderId }));

    public Task<IList<OrderDetail>> GetDetailsAsync(int orderId) =>
        SqlMapper.QueryAsync<OrderDetail>(Statement("GetDetails", new { OrderId = orderId }));

    public Task<IList<Order>> GetRecentAsync() =>
        SqlMapper.QueryAsync<Order>(Statement("GetRecent"));

    public Task<DashboardSummary> GetDashboardSummaryAsync(DateTime monthStart) =>
        SqlMapper.QuerySingleAsync<DashboardSummary>(Statement("GetDashboardSummary",
            new { MonthStart = monthStart, NextMonthStart = monthStart.AddMonths(1) }));

    /// <returns>採番された受注ID</returns>
    public Task<int> InsertAsync(Order order) =>
        SqlMapper.ExecuteScalarAsync<int>(Statement("Insert", order));

    public Task<int> InsertDetailAsync(OrderDetail detail) =>
        SqlMapper.ExecuteAsync(Statement("InsertDetail", detail));

    /// <returns>更新件数（0 の場合は排他エラーまたは変更不可のステータス）</returns>
    public Task<int> UpdateAsync(Order order) =>
        SqlMapper.ExecuteAsync(Statement("Update", order));

    public Task<int> UpdateStatusAsync(int orderId, int version, int status) =>
        SqlMapper.ExecuteAsync(Statement("UpdateStatus", new { OrderId = orderId, Version = version, Status = status }));

    public Task<int> DeleteDetailsAsync(int orderId) =>
        SqlMapper.ExecuteAsync(Statement("DeleteDetails", new { OrderId = orderId }));
}
