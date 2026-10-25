package com.example.ordermanagement.model;

/** ページング付き検索条件の基底クラス */
public abstract class PagingCondition {

    private int page = 1;

    public int getPage() {
        return page;
    }

    public void setPage(int page) {
        this.page = Math.max(1, page);
    }

    public int getPageSize() {
        return 10;
    }

    /** Mapper XML の OFFSET 句に渡す読み飛ばし件数 */
    public int getOffset() {
        return (page - 1) * getPageSize();
    }
}
