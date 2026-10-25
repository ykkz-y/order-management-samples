package com.example.ordermanagement.web;

import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.validation.BindingResult;
import org.springframework.validation.ObjectError;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.ModelAttribute;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.server.ResponseStatusException;
import org.springframework.web.servlet.mvc.support.RedirectAttributes;

import com.example.ordermanagement.model.Customer;
import com.example.ordermanagement.model.CustomerSearchCondition;
import com.example.ordermanagement.service.BusinessException;
import com.example.ordermanagement.service.CustomerService;

import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;

@Controller
@RequestMapping("/Customers")
@RequiredArgsConstructor
public class CustomersController {

    private static final String EDIT_VIEW = "customers/edit";

    private final CustomerService customerService;

    @GetMapping
    public String index(@ModelAttribute("condition") CustomerSearchCondition condition, BindingResult bindingResult,
            Model model) {
        model.addAttribute("result", customerService.search(condition));
        return "customers/index";
    }

    @GetMapping("/Create")
    public String create(Model model) {
        model.addAttribute("customer", new Customer());
        return EDIT_VIEW;
    }

    @PostMapping("/Create")
    public String create(@Valid @ModelAttribute("customer") Customer customer, BindingResult bindingResult,
            RedirectAttributes redirectAttributes) {
        if (bindingResult.hasErrors()) {
            return EDIT_VIEW;
        }

        try {
            customerService.create(customer);
        } catch (BusinessException ex) {
            bindingResult.addError(new ObjectError("customer", ex.getMessage()));
            return EDIT_VIEW;
        }

        redirectAttributes.addFlashAttribute("flashMessage", "顧客「" + customer.getCustomerName() + "」を登録しました。");
        return "redirect:/Customers";
    }

    @GetMapping("/Edit/{id}")
    public String edit(@PathVariable int id, Model model) {
        Customer customer = customerService.findById(id);
        if (customer == null) {
            throw new ResponseStatusException(HttpStatus.NOT_FOUND);
        }
        model.addAttribute("customer", customer);
        return EDIT_VIEW;
    }

    @PostMapping("/Edit")
    public String edit(@Valid @ModelAttribute("customer") Customer customer, BindingResult bindingResult,
            RedirectAttributes redirectAttributes) {
        if (bindingResult.hasErrors()) {
            return EDIT_VIEW;
        }

        try {
            customerService.update(customer);
        } catch (BusinessException ex) {
            bindingResult.addError(new ObjectError("customer", ex.getMessage()));
            return EDIT_VIEW;
        }

        redirectAttributes.addFlashAttribute("flashMessage", "顧客「" + customer.getCustomerName() + "」を更新しました。");
        return "redirect:/Customers";
    }

    @PostMapping("/Delete/{id}")
    public String delete(@PathVariable int id, @RequestParam int version, RedirectAttributes redirectAttributes) {
        try {
            customerService.delete(id, version);
            redirectAttributes.addFlashAttribute("flashMessage", "顧客を削除しました。");
        } catch (BusinessException ex) {
            redirectAttributes.addFlashAttribute("flashError", ex.getMessage());
        }
        return "redirect:/Customers";
    }
}
