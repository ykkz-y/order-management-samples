using OrderManagement.Web.Models;
using OrderManagement.Web.Repositories;

namespace OrderManagement.Web.Services;

public class CustomerService
{
    private readonly CustomerRepository _customers;

    public CustomerService(CustomerRepository customers)
    {
        _customers = customers;
    }

    public async Task<PagedResult<Customer>> SearchAsync(CustomerSearchCondition condition) => new()
    {
        Items = await _customers.SearchAsync(condition),
        TotalCount = await _customers.CountAsync(condition),
        Page = condition.Page,
        PageSize = condition.PageSize,
    };

    public Task<IList<Customer>> GetAllAsync() => _customers.GetAllAsync();

    public Task<Customer?> GetByIdAsync(int customerId) => _customers.GetByIdAsync(customerId);

    public async Task CreateAsync(Customer customer)
    {
        await EnsureCodeIsUniqueAsync(customer);
        customer.CustomerId = await _customers.InsertAsync(customer);
    }

    public async Task UpdateAsync(Customer customer)
    {
        await EnsureCodeIsUniqueAsync(customer);
        if (await _customers.UpdateAsync(customer) == 0)
        {
            throw new ConcurrencyException();
        }
    }

    public async Task DeleteAsync(int customerId, int version)
    {
        if (await _customers.DeleteAsync(customerId, version) == 0)
        {
            throw new ConcurrencyException();
        }
    }

    private async Task EnsureCodeIsUniqueAsync(Customer customer)
    {
        if (await _customers.ExistsCodeAsync(customer.CustomerCode, customer.CustomerId))
        {
            throw new BusinessException($"顧客コード「{customer.CustomerCode}」は既に使用されています。");
        }
    }
}
