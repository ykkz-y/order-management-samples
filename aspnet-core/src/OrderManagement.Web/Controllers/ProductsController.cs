using Microsoft.AspNetCore.Mvc;
using OrderManagement.Web.Models;
using OrderManagement.Web.Services;

namespace OrderManagement.Web.Controllers;

public class ProductsController : Controller
{
    private readonly ProductService _productService;

    public ProductsController(ProductService productService)
    {
        _productService = productService;
    }

    public async Task<IActionResult> Index(ProductSearchCondition condition)
    {
        ViewBag.Categories = await _productService.GetCategoriesAsync();
        return View(new SearchViewModel<ProductSearchCondition, Product>
        {
            Condition = condition,
            Result = await _productService.SearchAsync(condition),
        });
    }

    public IActionResult Create()
    {
        return View("Edit", new Product());
    }

    [HttpPost]
    [ValidateAntiForgeryToken]
    public async Task<IActionResult> Create(Product product)
    {
        if (!ModelState.IsValid)
        {
            return View("Edit", product);
        }

        try
        {
            await _productService.CreateAsync(product);
        }
        catch (BusinessException ex)
        {
            ModelState.AddModelError("", ex.Message);
            return View("Edit", product);
        }

        TempData["Message"] = $"商品「{product.ProductName}」を登録しました。";
        return RedirectToAction(nameof(Index));
    }

    public async Task<IActionResult> Edit(int id)
    {
        var product = await _productService.GetByIdAsync(id);
        if (product == null)
        {
            return NotFound();
        }
        return View(product);
    }

    [HttpPost]
    [ValidateAntiForgeryToken]
    public async Task<IActionResult> Edit(Product product)
    {
        if (!ModelState.IsValid)
        {
            return View(product);
        }

        try
        {
            await _productService.UpdateAsync(product);
        }
        catch (BusinessException ex)
        {
            ModelState.AddModelError("", ex.Message);
            return View(product);
        }

        TempData["Message"] = $"商品「{product.ProductName}」を更新しました。";
        return RedirectToAction(nameof(Index));
    }

    [HttpPost]
    [ValidateAntiForgeryToken]
    public async Task<IActionResult> Delete(int id, int version)
    {
        try
        {
            await _productService.DeleteAsync(id, version);
            TempData["Message"] = "商品を削除しました。";
        }
        catch (BusinessException ex)
        {
            TempData["Error"] = ex.Message;
        }
        return RedirectToAction(nameof(Index));
    }
}
