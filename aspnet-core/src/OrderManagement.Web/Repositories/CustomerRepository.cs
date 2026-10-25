using OrderManagement.Web.Models;
using SmartSql;

namespace OrderManagement.Web.Repositories;

/// <summary>顧客マスタのデータアクセス（SqlMaps/Customer.xml）</summary>
public class CustomerRepository : RepositoryBase
{
    public CustomerRepository(ISqlMapper sqlMapper) : base(sqlMapper)
    {
    }

    protected override string Scope => "Customer";

    public Task<IList<Customer>> SearchAsync(CustomerSearchCondition condition) =>
        SqlMapper.QueryAsync<Customer>(Statement("Search", condition));

    public Task<int> CountAsync(CustomerSearchCondition condition) =>
        SqlMapper.ExecuteScalarAsync<int>(Statement("Count", condition));

    public Task<IList<Customer>> GetAllAsync() =>
        SqlMapper.QueryAsync<Customer>(Statement("GetAll"));

    public Task<Customer?> GetByIdAsync(int customerId) =>
        SqlMapper.QuerySingleAsync<Customer?>(Statement("GetById", new { CustomerId = customerId }));

    public async Task<bool> ExistsCodeAsync(string customerCode, int excludeCustomerId) =>
        await SqlMapper.ExecuteScalarAsync<int>(
            Statement("CountByCode", new { CustomerCode = customerCode, CustomerId = excludeCustomerId })) > 0;

    /// <returns>採番された顧客ID</returns>
    public Task<int> InsertAsync(Customer customer) =>
        SqlMapper.ExecuteScalarAsync<int>(Statement("Insert", customer));

    /// <returns>更新件数（0 の場合は排他エラー）</returns>
    public Task<int> UpdateAsync(Customer customer) =>
        SqlMapper.ExecuteAsync(Statement("Update", customer));

    public Task<int> DeleteAsync(int customerId, int version) =>
        SqlMapper.ExecuteAsync(Statement("Delete", new { CustomerId = customerId, Version = version }));
}
