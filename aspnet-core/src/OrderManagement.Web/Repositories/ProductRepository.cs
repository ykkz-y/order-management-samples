using OrderManagement.Web.Models;
using SmartSql;

namespace OrderManagement.Web.Repositories;

/// <summary>商品マスタのデータアクセス（SqlMaps/Product.xml）</summary>
public class ProductRepository : RepositoryBase
{
    public ProductRepository(ISqlMapper sqlMapper) : base(sqlMapper)
    {
    }

    protected override string Scope => "Product";

    public Task<IList<Product>> SearchAsync(ProductSearchCondition condition) =>
        SqlMapper.QueryAsync<Product>(Statement("Search", condition));

    public Task<int> CountAsync(ProductSearchCondition condition) =>
        SqlMapper.ExecuteScalarAsync<int>(Statement("Count", condition));

    public Task<IList<Product>> GetAllAsync() =>
        SqlMapper.QueryAsync<Product>(Statement("GetAll"));

    public Task<IList<string>> GetCategoriesAsync() =>
        SqlMapper.QueryAsync<string>(Statement("GetCategories"));

    public Task<Product?> GetByIdAsync(int productId) =>
        SqlMapper.QuerySingleAsync<Product?>(Statement("GetById", new { ProductId = productId }));

    public async Task<bool> ExistsCodeAsync(string productCode, int excludeProductId) =>
        await SqlMapper.ExecuteScalarAsync<int>(
            Statement("CountByCode", new { ProductCode = productCode, ProductId = excludeProductId })) > 0;

    /// <returns>採番された商品ID</returns>
    public Task<int> InsertAsync(Product product) =>
        SqlMapper.ExecuteScalarAsync<int>(Statement("Insert", product));

    /// <returns>更新件数（0 の場合は排他エラー）</returns>
    public Task<int> UpdateAsync(Product product) =>
        SqlMapper.ExecuteAsync(Statement("Update", product));

    public Task<int> DeleteAsync(int productId, int version) =>
        SqlMapper.ExecuteAsync(Statement("Delete", new { ProductId = productId, Version = version }));
}
