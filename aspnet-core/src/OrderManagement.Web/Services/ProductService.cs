using OrderManagement.Web.Models;
using OrderManagement.Web.Repositories;

namespace OrderManagement.Web.Services;

public class ProductService
{
    private readonly ProductRepository _products;

    public ProductService(ProductRepository products)
    {
        _products = products;
    }

    public async Task<PagedResult<Product>> SearchAsync(ProductSearchCondition condition) => new()
    {
        Items = await _products.SearchAsync(condition),
        TotalCount = await _products.CountAsync(condition),
        Page = condition.Page,
        PageSize = condition.PageSize,
    };

    public Task<IList<Product>> GetAllAsync() => _products.GetAllAsync();

    public Task<IList<string>> GetCategoriesAsync() => _products.GetCategoriesAsync();

    public Task<Product?> GetByIdAsync(int productId) => _products.GetByIdAsync(productId);

    public async Task CreateAsync(Product product)
    {
        await EnsureCodeIsUniqueAsync(product);
        product.ProductId = await _products.InsertAsync(product);
    }

    public async Task UpdateAsync(Product product)
    {
        await EnsureCodeIsUniqueAsync(product);
        if (await _products.UpdateAsync(product) == 0)
        {
            throw new ConcurrencyException();
        }
    }

    public async Task DeleteAsync(int productId, int version)
    {
        if (await _products.DeleteAsync(productId, version) == 0)
        {
            throw new ConcurrencyException();
        }
    }

    private async Task EnsureCodeIsUniqueAsync(Product product)
    {
        if (await _products.ExistsCodeAsync(product.ProductCode, product.ProductId))
        {
            throw new BusinessException($"商品コード「{product.ProductCode}」は既に使用されています。");
        }
    }
}
