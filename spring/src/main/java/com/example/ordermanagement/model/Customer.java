package com.example.ordermanagement.model;

import java.time.LocalDateTime;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;
import lombok.Data;

/** 顧客マスタ */
@Data
public class Customer {

    /** 未登録の場合は 0 */
    private int customerId;

    @NotBlank(message = "顧客コードを入力してください。")
    @Pattern(regexp = "^[0-9A-Za-z]{1,10}$", message = "顧客コードは半角英数字10文字以内で入力してください。")
    private String customerCode;

    @NotBlank(message = "顧客名を入力してください。")
    @Size(max = 100, message = "顧客名は100文字以内で入力してください。")
    private String customerName;

    @Size(max = 100, message = "顧客名カナは100文字以内で入力してください。")
    private String customerKana;

    @Pattern(regexp = "^\\d{3}-\\d{4}$", message = "郵便番号は 123-4567 の形式で入力してください。")
    private String postalCode;

    @Size(max = 200, message = "住所は200文字以内で入力してください。")
    private String address;

    @Pattern(regexp = "^[0-9\\-]{1,20}$", message = "電話番号は半角数字とハイフンで入力してください。")
    private String tel;

    @Pattern(regexp = "^[^@]+@[^@]+$", message = "メールアドレスの形式が正しくありません。")
    @Size(max = 100, message = "メールアドレスは100文字以内で入力してください。")
    private String email;

    /** 楽観的排他制御用のバージョン番号 */
    private int version;

    private LocalDateTime createdAt;

    private LocalDateTime updatedAt;
}
