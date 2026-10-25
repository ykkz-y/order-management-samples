using System.Text.Encodings.Web;
using System.Text.Unicode;
using Microsoft.Extensions.WebEncoders;
using OrderManagement.Web.Repositories;
using OrderManagement.Web.Services;
using SmartSql;

var builder = WebApplication.CreateBuilder(args);

// Add services to the container.
builder.Services.AddControllersWithViews();

// 日本語を &#x...; 形式の数値文字参照にせず、そのまま HTML に出力する
builder.Services.Configure<WebEncoderOptions>(options =>
{
    options.TextEncoderSettings = new TextEncoderSettings(UnicodeRanges.All);
});

// SmartSql（MyBatis 形式の SQL マッパー）。SmartSqlMapConfig.xml を読み込み、
// ${ConnectionString} を appsettings.json の接続文字列で置き換える。
var connectionString = builder.Configuration.GetConnectionString("OrderManagement")
    ?? throw new InvalidOperationException("接続文字列 'OrderManagement' が設定されていません。");
builder.Services.AddSmartSql((serviceProvider, smartSqlBuilder) =>
{
    smartSqlBuilder.UseProperties(new[]
    {
        new KeyValuePair<string, string>("ConnectionString", connectionString),
    });
});

builder.Services.AddScoped<CustomerRepository>();
builder.Services.AddScoped<ProductRepository>();
builder.Services.AddScoped<OrderRepository>();
builder.Services.AddScoped<CustomerService>();
builder.Services.AddScoped<ProductService>();
builder.Services.AddScoped<OrderService>();

var app = builder.Build();

// Configure the HTTP request pipeline.
if (!app.Environment.IsDevelopment())
{
    app.UseExceptionHandler("/Home/Error");
    // The default HSTS value is 30 days. You may want to change this for production scenarios, see https://aka.ms/aspnetcore-hsts.
    app.UseHsts();
}

app.UseHttpsRedirection();
app.UseStaticFiles();

app.UseRouting();

app.UseAuthorization();

app.MapControllerRoute(
    name: "default",
    pattern: "{controller=Home}/{action=Index}/{id?}");

app.Run();
