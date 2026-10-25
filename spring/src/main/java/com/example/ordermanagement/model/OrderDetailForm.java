package com.example.ordermanagement.model;

import java.math.BigDecimal;

import jakarta.validation.constraints.DecimalMax;
import jakarta.validation.constraints.DecimalMin;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotNull;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

/** 受注明細 1 行分の入力内容。商品が未選択の行は登録時に無視する */
@Data
@NoArgsConstructor
@AllArgsConstructor
public class OrderDetailForm {

    private Integer productId;

    @NotNull(message = "単価は0～99999999の範囲で入力してください。")
    @DecimalMin(value = "0", message = "単価は0～99999999の範囲で入力してください。")
    @DecimalMax(value = "99999999", message = "単価は0～99999999の範囲で入力してください。")
    private BigDecimal unitPrice = BigDecimal.ZERO;

    @NotNull(message = "数量は1～9999の範囲で入力してください。")
    @Min(value = 1, message = "数量は1～9999の範囲で入力してください。")
    @Max(value = 9999, message = "数量は1～9999の範囲で入力してください。")
    private Integer quantity = 1;
}
