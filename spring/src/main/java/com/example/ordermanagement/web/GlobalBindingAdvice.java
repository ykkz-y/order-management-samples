package com.example.ordermanagement.web;

import java.beans.PropertyEditorSupport;

import org.springframework.web.bind.WebDataBinder;
import org.springframework.web.bind.annotation.ControllerAdvice;
import org.springframework.web.bind.annotation.InitBinder;

/** 全コントローラ共通の入力値バインド設定 */
@ControllerAdvice
public class GlobalBindingAdvice {

    /** 未入力（空文字・空白のみ）の文字列項目は null として扱う */
    @InitBinder
    public void initBinder(WebDataBinder binder) {
        binder.registerCustomEditor(String.class, new PropertyEditorSupport() {
            @Override
            public void setAsText(String text) {
                setValue(text == null || text.isBlank() ? null : text);
            }
        });
    }
}
