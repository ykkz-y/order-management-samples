package com.example.ordermanagement.service;

/** 画面にメッセージを表示して利用者に再操作を促す業務エラー */
public class BusinessException extends RuntimeException {

    public BusinessException(String message) {
        super(message);
    }
}
