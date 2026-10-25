<?php

namespace App\Http\Controllers;

use App\Models\Order;
use App\Services\OrderService;

class HomeController extends Controller
{
    public function index(OrderService $orderService)
    {
        return view('home.index', [
            'summary' => $orderService->dashboardSummary(),
            'recentOrders' => Order::with('customer')->orderByDesc('order_id')->limit(5)->get(),
        ]);
    }
}
