package com.example.ordermanagement.model;

import lombok.Getter;
import lombok.Setter;

@Getter
@Setter
public class ProductSearchCondition extends PagingCondition {

    /** 前方一致 */
    private String productCode;

    /** 部分一致 */
    private String productName;

    private String category;
}
