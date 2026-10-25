package com.example.ordermanagement.service;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import com.example.ordermanagement.mapper.OrderMapper;
import com.example.ordermanagement.model.DashboardSummary;
import com.example.ordermanagement.model.Order;
import com.example.ordermanagement.model.OrderDetail;
import com.example.ordermanagement.model.OrderDetailForm;
import com.example.ordermanagement.model.OrderForm;
import com.example.ordermanagement.model.OrderSearchCondition;
import com.example.ordermanagement.model.OrderStatus;
import com.example.ordermanagement.model.PagedResult;

import lombok.RequiredArgsConstructor;

@Service
@RequiredArgsConstructor
public class OrderService {

    /** 消費税率 */
    private static final BigDecimal TAX_RATE = new BigDecimal("0.10");

    private final OrderMapper orderMapper;

    public PagedResult<Order> search(OrderSearchCondition condition) {
        return new PagedResult<>(orderMapper.search(condition), orderMapper.count(condition), condition);
    }

    /** 受注ヘッダと明細を取得する */
    public Order findById(int orderId) {
        Order order = orderMapper.findById(orderId);
        if (order != null) {
            order.setDetails(orderMapper.findDetails(orderId));
        }
        return order;
    }

    public DashboardSummary getDashboardSummary() {
        LocalDate monthStart = LocalDate.now().withDayOfMonth(1);
        return orderMapper.getDashboardSummary(monthStart, monthStart.plusMonths(1));
    }

    public List<Order> findRecent() {
        return orderMapper.findRecent();
    }

    /**
     * 受注を登録する。ヘッダと明細を 1 トランザクションで登録し、
     * 途中で例外が発生した場合はすべてロールバックされる。
     *
     * @return 採番された受注ID
     */
    @Transactional
    public int create(OrderForm form) {
        Order order = buildOrder(form);
        orderMapper.insert(order);
        insertDetails(order);
        return order.getOrderId();
    }

    /** 受注を変更する（明細は全件入れ替え） */
    @Transactional
    public void update(OrderForm form) {
        Order order = buildOrder(form);
        if (orderMapper.update(order) == 0) {
            throw new ConcurrencyException();
        }
        orderMapper.deleteDetails(order.getOrderId());
        insertDetails(order);
    }

    @Transactional
    public void ship(int orderId, int version) {
        changeStatus(orderId, version, OrderStatus.SHIPPED);
    }

    @Transactional
    public void cancel(int orderId, int version) {
        changeStatus(orderId, version, OrderStatus.CANCELLED);
    }

    private void changeStatus(int orderId, int version, int status) {
        if (orderMapper.updateStatus(orderId, version, status) == 0) {
            throw new ConcurrencyException();
        }
    }

    private void insertDetails(Order order) {
        for (OrderDetail detail : order.getDetails()) {
            detail.setOrderId(order.getOrderId());
            orderMapper.insertDetail(detail);
        }
    }

    /** 入力内容から受注エンティティを組み立て、金額を計算する */
    private static Order buildOrder(OrderForm form) {
        List<OrderDetail> details = new ArrayList<>();
        for (OrderDetailForm row : form.getDetails()) {
            if (row.getProductId() == null) {
                continue;
            }
            OrderDetail detail = new OrderDetail();
            detail.setRowNo(details.size() + 1);
            detail.setProductId(row.getProductId());
            detail.setUnitPrice(row.getUnitPrice());
            detail.setQuantity(row.getQuantity());
            detail.setAmount(row.getUnitPrice().multiply(BigDecimal.valueOf(row.getQuantity())));
            details.add(detail);
        }
        if (details.isEmpty()) {
            throw new BusinessException("明細を1行以上入力してください。");
        }

        BigDecimal subTotal = details.stream().map(OrderDetail::getAmount).reduce(BigDecimal.ZERO, BigDecimal::add);
        BigDecimal taxAmount = subTotal.multiply(TAX_RATE).setScale(0, RoundingMode.FLOOR);

        Order order = new Order();
        order.setOrderId(form.getOrderId());
        order.setVersion(form.getVersion());
        order.setOrderDate(form.getOrderDate());
        order.setCustomerId(form.getCustomerId());
        order.setStatus(OrderStatus.RECEIVED);
        order.setSubTotal(subTotal);
        order.setTaxAmount(taxAmount);
        order.setTotalAmount(subTotal.add(taxAmount));
        order.setRemarks(form.getRemarks());
        order.setDetails(details);
        return order;
    }
}
