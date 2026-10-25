using SmartSql;

namespace OrderManagement.Web.Repositories;

/// <summary>
/// SmartSql の ISqlMapper を使うリポジトリの基底クラス。
/// Scope は SqlMap XML の Scope 属性、sqlId は Statement の Id に対応する。
/// </summary>
public abstract class RepositoryBase
{
    protected RepositoryBase(ISqlMapper sqlMapper)
    {
        SqlMapper = sqlMapper;
    }

    protected ISqlMapper SqlMapper { get; }

    protected abstract string Scope { get; }

    protected RequestContext Statement(string sqlId, object? request = null) => new()
    {
        Scope = Scope,
        SqlId = sqlId,
        Request = request,
    };
}
