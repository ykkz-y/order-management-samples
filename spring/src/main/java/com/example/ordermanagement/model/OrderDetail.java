package com.example.ordermanagement.model;

import java.math.BigDecimal;

import lombok.Data;

/** 受注明細。商品コード・商品名は商品マスタとの結合結果 */
@Data
public class OrderDetail {

    private int orderId;
    private int rowNo;
    private int productId;
    private String productCode;
    private String productName;
    private BigDecimal unitPrice;
    private int quantity;
    private BigDecimal amount;
}
