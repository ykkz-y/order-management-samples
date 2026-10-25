using Microsoft.AspNetCore.Mvc;
using OrderManagement.Web.Models;
using OrderManagement.Web.Services;

namespace OrderManagement.Web.Controllers;

public class OrdersController : Controller
{
    private readonly OrderService _orderService;
    private readonly CustomerService _customerService;
    private readonly ProductService _productService;

    public OrdersController(OrderService orderService, CustomerService customerService, ProductService productService)
    {
        _orderService = orderService;
        _customerService = customerService;
        _productService = productService;
    }

    public async Task<IActionResult> Index(OrderSearchCondition condition)
    {
        ViewBag.Customers = await _customerService.GetAllAsync();
        return View(new SearchViewModel<OrderSearchCondition, Order>
        {
            Condition = condition,
            Result = await _orderService.SearchAsync(condition),
        });
    }

    public async Task<IActionResult> Details(int id)
    {
        var order = await _orderService.GetByIdAsync(id);
        if (order == null)
        {
            return NotFound();
        }
        return View(order);
    }

    public async Task<IActionResult> Create()
    {
        var form = new OrderFormModel
        {
            OrderDate = DateTime.Today,
            Details = { new OrderDetailFormModel() },
        };
        return await EditViewAsync(form);
    }

    [HttpPost]
    [ValidateAntiForgeryToken]
    public async Task<IActionResult> Create(OrderFormModel form)
    {
        if (!ModelState.IsValid)
        {
            return await EditViewAsync(form);
        }

        int orderId;
        try
        {
            orderId = await _orderService.CreateAsync(form);
        }
        catch (BusinessException ex)
        {
            ModelState.AddModelError("", ex.Message);
            return await EditViewAsync(form);
        }

        TempData["Message"] = "受注を登録しました。";
        return RedirectToAction(nameof(Details), new { id = orderId });
    }

    public async Task<IActionResult> Edit(int id)
    {
        var order = await _orderService.GetByIdAsync(id);
        if (order == null)
        {
            return NotFound();
        }
        if (!order.CanEdit)
        {
            TempData["Error"] = $"{order.StatusName}の受注は変更できません。";
            return RedirectToAction(nameof(Details), new { id });
        }

        var form = new OrderFormModel
        {
            OrderId = order.OrderId,
            OrderNo = order.OrderNo,
            Version = order.Version,
            OrderDate = order.OrderDate,
            CustomerId = order.CustomerId,
            Remarks = order.Remarks,
            Details = order.Details
                .Select(d => new OrderDetailFormModel { ProductId = d.ProductId, UnitPrice = d.UnitPrice, Quantity = d.Quantity })
                .ToList(),
        };
        return await EditViewAsync(form);
    }

    [HttpPost]
    [ValidateAntiForgeryToken]
    public async Task<IActionResult> Edit(OrderFormModel form)
    {
        if (!ModelState.IsValid)
        {
            return await EditViewAsync(form);
        }

        try
        {
            await _orderService.UpdateAsync(form);
        }
        catch (BusinessException ex)
        {
            ModelState.AddModelError("", ex.Message);
            return await EditViewAsync(form);
        }

        TempData["Message"] = "受注を更新しました。";
        return RedirectToAction(nameof(Details), new { id = form.OrderId });
    }

    [HttpPost]
    [ValidateAntiForgeryToken]
    public async Task<IActionResult> Ship(int id, int version)
    {
        return await ChangeStatusAsync(id, () => _orderService.ShipAsync(id, version), "出荷済にしました。");
    }

    [HttpPost]
    [ValidateAntiForgeryToken]
    public async Task<IActionResult> Cancel(int id, int version)
    {
        return await ChangeStatusAsync(id, () => _orderService.CancelAsync(id, version), "受注をキャンセルしました。");
    }

    private async Task<IActionResult> ChangeStatusAsync(int id, Func<Task> change, string message)
    {
        try
        {
            await change();
            TempData["Message"] = message;
        }
        catch (BusinessException ex)
        {
            TempData["Error"] = ex.Message;
        }
        return RedirectToAction(nameof(Details), new { id });
    }

    private async Task<IActionResult> EditViewAsync(OrderFormModel form)
    {
        if (form.Details.Count == 0)
        {
            form.Details.Add(new OrderDetailFormModel());
        }
        ViewBag.Customers = await _customerService.GetAllAsync();
        ViewBag.Products = await _productService.GetAllAsync();
        return View("Edit", form);
    }
}
