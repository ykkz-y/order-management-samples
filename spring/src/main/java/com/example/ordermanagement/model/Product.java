package com.example.ordermanagement.model;

import java.math.BigDecimal;
import java.time.LocalDateTime;

import jakarta.validation.constraints.DecimalMax;
import jakarta.validation.constraints.DecimalMin;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;
import lombok.Data;

/** 商品マスタ */
@Data
public class Product {

    /** 未登録の場合は 0 */
    private int productId;

    @NotBlank(message = "商品コードを入力してください。")
    @Pattern(regexp = "^[0-9A-Za-z]{1,10}$", message = "商品コードは半角英数字10文字以内で入力してください。")
    private String productCode;

    @NotBlank(message = "商品名を入力してください。")
    @Size(max = 100, message = "商品名は100文字以内で入力してください。")
    private String productName;

    @Size(max = 50, message = "カテゴリは50文字以内で入力してください。")
    private String category;

    @NotNull(message = "単価を入力してください。")
    @DecimalMin(value = "0", message = "単価は0～99999999の範囲で入力してください。")
    @DecimalMax(value = "99999999", message = "単価は0～99999999の範囲で入力してください。")
    private BigDecimal unitPrice = BigDecimal.ZERO;

    /** 楽観的排他制御用のバージョン番号 */
    private int version;

    private LocalDateTime createdAt;

    private LocalDateTime updatedAt;
}
