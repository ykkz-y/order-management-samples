package com.example.ordermanagement.model;

import java.util.List;

import lombok.Getter;

/** 1 ページ分の検索結果とページ情報 */
@Getter
public class PagedResult<T> {

    private final List<T> items;
    private final int totalCount;
    private final int page;
    private final int pageSize;

    public PagedResult(List<T> items, int totalCount, PagingCondition condition) {
        this.items = items;
        this.totalCount = totalCount;
        this.page = condition.getPage();
        this.pageSize = condition.getPageSize();
    }

    public int getTotalPages() {
        return (int) Math.ceil(totalCount / (double) pageSize);
    }

    /** 表示中の先頭行が全体の何件目か */
    public int getFrom() {
        return (page - 1) * pageSize + 1;
    }

    /** 表示中の最終行が全体の何件目か */
    public int getTo() {
        return Math.min(page * pageSize, totalCount);
    }
}
