package com.example.ordermanagement.web;

import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.GetMapping;

import com.example.ordermanagement.service.OrderService;

import lombok.RequiredArgsConstructor;

@Controller
@RequiredArgsConstructor
public class HomeController {

    private final OrderService orderService;

    @GetMapping("/")
    public String index(Model model) {
        model.addAttribute("summary", orderService.getDashboardSummary());
        model.addAttribute("recentOrders", orderService.findRecent());
        return "home/index";
    }
}
