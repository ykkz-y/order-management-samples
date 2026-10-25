package com.example.ordermanagement.model;

import java.math.BigDecimal;

import lombok.Data;

/** トップ画面の集計値 */
@Data
public class DashboardSummary {

    private int monthlyOrderCount;
    private BigDecimal monthlyTotalAmount;
    private int unshippedCount;
    private int customerCount;
    private int productCount;
}
