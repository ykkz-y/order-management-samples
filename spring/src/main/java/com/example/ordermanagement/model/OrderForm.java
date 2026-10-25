package com.example.ordermanagement.model;

import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;

import org.springframework.format.annotation.DateTimeFormat;

import jakarta.validation.Valid;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;
import lombok.Data;

/** 受注登録・変更画面の入力内容 */
@Data
public class OrderForm {

    /** 未登録の場合は 0 */
    private int orderId;

    private String orderNo;

    private int version;

    @NotNull(message = "受注日を入力してください。")
    @DateTimeFormat(iso = DateTimeFormat.ISO.DATE)
    private LocalDate orderDate;

    @NotNull(message = "顧客を選択してください。")
    private Integer customerId;

    @Size(max = 500, message = "備考は500文字以内で入力してください。")
    private String remarks;

    @Valid
    private List<OrderDetailForm> details = new ArrayList<>();

    public boolean isNewOrder() {
        return orderId == 0;
    }
}
