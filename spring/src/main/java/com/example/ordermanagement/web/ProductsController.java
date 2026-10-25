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

import com.example.ordermanagement.model.Product;
import com.example.ordermanagement.model.ProductSearchCondition;
import com.example.ordermanagement.service.BusinessException;
import com.example.ordermanagement.service.ProductService;

import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;

@Controller
@RequestMapping("/Products")
@RequiredArgsConstructor
public class ProductsController {

    private static final String EDIT_VIEW = "products/edit";

    private final ProductService productService;

    @GetMapping
    public String index(@ModelAttribute("condition") ProductSearchCondition condition, BindingResult bindingResult,
            Model model) {
        model.addAttribute("categories", productService.findCategories());
        model.addAttribute("result", productService.search(condition));
        return "products/index";
    }

    @GetMapping("/Create")
    public String create(Model model) {
        model.addAttribute("product", new Product());
        return EDIT_VIEW;
    }

    @PostMapping("/Create")
    public String create(@Valid @ModelAttribute("product") Product product, BindingResult bindingResult,
            RedirectAttributes redirectAttributes) {
        if (bindingResult.hasErrors()) {
            return EDIT_VIEW;
        }

        try {
            productService.create(product);
        } catch (BusinessException ex) {
            bindingResult.addError(new ObjectError("product", ex.getMessage()));
            return EDIT_VIEW;
        }

        redirectAttributes.addFlashAttribute("flashMessage", "商品「" + product.getProductName() + "」を登録しました。");
        return "redirect:/Products";
    }

    @GetMapping("/Edit/{id}")
    public String edit(@PathVariable int id, Model model) {
        Product product = productService.findById(id);
        if (product == null) {
            throw new ResponseStatusException(HttpStatus.NOT_FOUND);
        }
        model.addAttribute("product", product);
        return EDIT_VIEW;
    }

    @PostMapping("/Edit")
    public String edit(@Valid @ModelAttribute("product") Product product, BindingResult bindingResult,
            RedirectAttributes redirectAttributes) {
        if (bindingResult.hasErrors()) {
            return EDIT_VIEW;
        }

        try {
            productService.update(product);
        } catch (BusinessException ex) {
            bindingResult.addError(new ObjectError("product", ex.getMessage()));
            return EDIT_VIEW;
        }

        redirectAttributes.addFlashAttribute("flashMessage", "商品「" + product.getProductName() + "」を更新しました。");
        return "redirect:/Products";
    }

    @PostMapping("/Delete/{id}")
    public String delete(@PathVariable int id, @RequestParam int version, RedirectAttributes redirectAttributes) {
        try {
            productService.delete(id, version);
            redirectAttributes.addFlashAttribute("flashMessage", "商品を削除しました。");
        } catch (BusinessException ex) {
            redirectAttributes.addFlashAttribute("flashError", ex.getMessage());
        }
        return "redirect:/Products";
    }
}
