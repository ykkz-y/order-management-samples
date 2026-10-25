package com.example.ordermanagement.service;

/** 楽観的排他制御エラー（他の利用者が先に更新・削除した） */
public class ConcurrencyException extends BusinessException {

    public ConcurrencyException() {
        super("他の利用者によってデータが更新または削除されています。最新の内容を確認してからやり直してください。");
    }
}
