package com.example.ordermanagement.model;

import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.Map;

/** 受注ステータス */
public final class OrderStatus {

    public static final int RECEIVED = 0;
    public static final int SHIPPED = 1;
    public static final int CANCELLED = 9;

    public static final Map<Integer, String> NAMES;

    static {
        Map<Integer, String> names = new LinkedHashMap<>();
        names.put(RECEIVED, "受注");
        names.put(SHIPPED, "出荷済");
        names.put(CANCELLED, "キャンセル");
        NAMES = Collections.unmodifiableMap(names);
    }

    private OrderStatus() {
    }

    public static String getName(int status) {
        return NAMES.getOrDefault(status, "不明");
    }
}
