package com.example.ordermanagement.web;

import java.time.LocalDate;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Locale;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import java.util.stream.Collectors;

import org.springframework.context.MessageSource;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.validation.BindingResult;
import org.springframework.validation.FieldError;
import org.springframework.validation.ObjectError;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.ModelAttribute;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.server.ResponseStatusException;
import org.springframework.web.servlet.mvc.support.RedirectAttributes;

import com.example.ordermanagement.model.Order;
import com.example.ordermanagement.model.OrderDetailForm;
import com.example.ordermanagement.model.OrderForm;
import com.example.ordermanagement.model.OrderSearchCondition;
import com.example.ordermanagement.model.OrderStatus;
import com.example.ordermanagement.service.BusinessException;
import com.example.ordermanagement.service.CustomerService;
import com.example.ordermanagement.service.OrderService;
import com.example.ordermanagement.service.ProductService;

import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;

@Controller
@RequestMapping("/Orders")
@RequiredArgsConstructor
public class OrdersController {

    /** エラーメッセージを画面の項目順に並べるための定義 */
    private static final List<String> FIELD_ORDER = List.of("orderDate", "customerId", "remarks", "details");
    private static final Pattern DETAIL_FIELD = Pattern.compile("details\\[(\\d+)]\\.(\\w+)");

    private final OrderService orderService;
    private final CustomerService customerService;
    private final ProductService productService;
    private final MessageSource messageSource;

    @GetMapping
    public String index(@ModelAttribute("condition") OrderSearchCondition condition, BindingResult bindingResult,
            Model model) {
        model.addAttribute("customers", customerService.findAll());
        model.addAttribute("statusNames", OrderStatus.NAMES);
        model.addAttribute("result", orderService.search(condition));
        return "orders/index";
    }

    @GetMapping("/Details/{id}")
    public String details(@PathVariable int id, Model model) {
        model.addAttribute("order", findOrder(id));
        return "orders/details";
    }

    @GetMapping("/Create")
    public String create(Model model) {
        OrderForm form = new OrderForm();
        form.setOrderDate(LocalDate.now());
        model.addAttribute("orderForm", form);
        return editView(form, null, model);
    }

    @PostMapping("/Create")
    public String create(@Valid @ModelAttribute("orderForm") OrderForm form, BindingResult bindingResult, Model model,
            RedirectAttributes redirectAttributes) {
        if (bindingResult.hasErrors()) {
            return editView(form, bindingResult, model);
        }

        int orderId;
        try {
            orderId = orderService.create(form);
        } catch (BusinessException ex) {
            bindingResult.addError(new ObjectError("orderForm", ex.getMessage()));
            return editView(form, bindingResult, model);
        }

        redirectAttributes.addFlashAttribute("flashMessage", "受注を登録しました。");
        return "redirect:/Orders/Details/" + orderId;
    }

    @GetMapping("/Edit/{id}")
    public String edit(@PathVariable int id, Model model, RedirectAttributes redirectAttributes) {
        Order order = findOrder(id);
        if (!order.isCanEdit()) {
            redirectAttributes.addFlashAttribute("flashError", order.getStatusName() + "の受注は変更できません。");
            return "redirect:/Orders/Details/" + id;
        }

        OrderForm form = new OrderForm();
        form.setOrderId(order.getOrderId());
        form.setOrderNo(order.getOrderNo());
        form.setVersion(order.getVersion());
        form.setOrderDate(order.getOrderDate());
        form.setCustomerId(order.getCustomerId());
        form.setRemarks(order.getRemarks());
        form.setDetails(order.getDetails().stream()
                .map(d -> new OrderDetailForm(d.getProductId(), d.getUnitPrice(), d.getQuantity()))
                .collect(Collectors.toCollection(ArrayList::new)));
        model.addAttribute("orderForm", form);
        return editView(form, null, model);
    }

    @PostMapping("/Edit")
    public String edit(@Valid @ModelAttribute("orderForm") OrderForm form, BindingResult bindingResult, Model model,
            RedirectAttributes redirectAttributes) {
        if (bindingResult.hasErrors()) {
            return editView(form, bindingResult, model);
        }

        try {
            orderService.update(form);
        } catch (BusinessException ex) {
            bindingResult.addError(new ObjectError("orderForm", ex.getMessage()));
            return editView(form, bindingResult, model);
        }

        redirectAttributes.addFlashAttribute("flashMessage", "受注を更新しました。");
        return "redirect:/Orders/Details/" + form.getOrderId();
    }

    @PostMapping("/Ship/{id}")
    public String ship(@PathVariable int id, @RequestParam int version, RedirectAttributes redirectAttributes) {
        return changeStatus(id, () -> orderService.ship(id, version), "出荷済にしました。", redirectAttributes);
    }

    @PostMapping("/Cancel/{id}")
    public String cancel(@PathVariable int id, @RequestParam int version, RedirectAttributes redirectAttributes) {
        return changeStatus(id, () -> orderService.cancel(id, version), "受注をキャンセルしました。", redirectAttributes);
    }

    private String changeStatus(int id, Runnable change, String message, RedirectAttributes redirectAttributes) {
        try {
            change.run();
            redirectAttributes.addFlashAttribute("flashMessage", message);
        } catch (BusinessException ex) {
            redirectAttributes.addFlashAttribute("flashError", ex.getMessage());
        }
        return "redirect:/Orders/Details/" + id;
    }

    private Order findOrder(int id) {
        Order order = orderService.findById(id);
        if (order == null) {
            throw new ResponseStatusException(HttpStatus.NOT_FOUND);
        }
        return order;
    }

    private String editView(OrderForm form, BindingResult bindingResult, Model model) {
        if (form.getDetails().isEmpty()) {
            form.getDetails().add(new OrderDetailForm());
        }
        model.addAttribute("customers", customerService.findAll());
        model.addAttribute("products", productService.findAll());
        model.addAttribute("errorMessages", bindingResult == null ? List.of() : errorMessages(bindingResult));
        return "orders/edit";
    }

    /** 入力エラーを画面の項目順（明細は行番号順）に並べ、最後に業務エラーを付ける */
    private List<String> errorMessages(BindingResult bindingResult) {
        List<String> messages = new ArrayList<>();
        bindingResult.getFieldErrors().stream()
                .sorted(Comparator.comparing(OrdersController::sortKey))
                .forEach(e -> messages.add(messageSource.getMessage(e, Locale.JAPAN)));
        bindingResult.getGlobalErrors().forEach(e -> messages.add(messageSource.getMessage(e, Locale.JAPAN)));
        return messages;
    }

    private static String sortKey(FieldError error) {
        String field = error.getField();
        Matcher detail = DETAIL_FIELD.matcher(field);
        if (detail.matches()) {
            // 同じ行の中では 単価 → 数量 の順
            int column = "unitPrice".equals(detail.group(2)) ? 0 : 1;
            return String.format("%02d-%05d-%d", FIELD_ORDER.indexOf("details"), Integer.parseInt(detail.group(1)), column);
        }
        return String.format("%02d", FIELD_ORDER.indexOf(field));
    }
}
