using Microsoft.AspNetCore.Mvc;
using OrderManagement.Web.Models;
using OrderManagement.Web.Services;

namespace OrderManagement.Web.Controllers;

public class CustomersController : Controller
{
    private readonly CustomerService _customerService;

    public CustomersController(CustomerService customerService)
    {
        _customerService = customerService;
    }

    public async Task<IActionResult> Index(CustomerSearchCondition condition)
    {
        return View(new SearchViewModel<CustomerSearchCondition, Customer>
        {
            Condition = condition,
            Result = await _customerService.SearchAsync(condition),
        });
    }

    public IActionResult Create()
    {
        return View("Edit", new Customer());
    }

    [HttpPost]
    [ValidateAntiForgeryToken]
    public async Task<IActionResult> Create(Customer customer)
    {
        if (!ModelState.IsValid)
        {
            return View("Edit", customer);
        }

        try
        {
            await _customerService.CreateAsync(customer);
        }
        catch (BusinessException ex)
        {
            ModelState.AddModelError("", ex.Message);
            return View("Edit", customer);
        }

        TempData["Message"] = $"顧客「{customer.CustomerName}」を登録しました。";
        return RedirectToAction(nameof(Index));
    }

    public async Task<IActionResult> Edit(int id)
    {
        var customer = await _customerService.GetByIdAsync(id);
        if (customer == null)
        {
            return NotFound();
        }
        return View(customer);
    }

    [HttpPost]
    [ValidateAntiForgeryToken]
    public async Task<IActionResult> Edit(Customer customer)
    {
        if (!ModelState.IsValid)
        {
            return View(customer);
        }

        try
        {
            await _customerService.UpdateAsync(customer);
        }
        catch (BusinessException ex)
        {
            ModelState.AddModelError("", ex.Message);
            return View(customer);
        }

        TempData["Message"] = $"顧客「{customer.CustomerName}」を更新しました。";
        return RedirectToAction(nameof(Index));
    }

    [HttpPost]
    [ValidateAntiForgeryToken]
    public async Task<IActionResult> Delete(int id, int version)
    {
        try
        {
            await _customerService.DeleteAsync(id, version);
            TempData["Message"] = "顧客を削除しました。";
        }
        catch (BusinessException ex)
        {
            TempData["Error"] = ex.Message;
        }
        return RedirectToAction(nameof(Index));
    }
}
