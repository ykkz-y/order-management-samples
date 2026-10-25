package com.example.ordermanagement.model;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;

import lombok.Data;

/** 受注（ヘッダ）。顧客コード・顧客名は顧客マスタとの結合結果 */
@Data
public class Order {

    private int orderId;
    private String orderNo;
    private LocalDate orderDate;
    private int customerId;
    private String customerCode;
    private String customerName;
    private int status;
    private BigDecimal subTotal;
    private BigDecimal taxAmount;
    private BigDecimal totalAmount;
    private String remarks;
    private int version;
    private LocalDateTime createdAt;
    private LocalDateTime updatedAt;
    private List<OrderDetail> details = new ArrayList<>();

    public String getStatusName() {
        return OrderStatus.getName(status);
    }

    public boolean isCanEdit() {
        return status == OrderStatus.RECEIVED;
    }
}
