package com.example.ordermanagement.model;

import lombok.Getter;
import lombok.Setter;

@Getter
@Setter
public class CustomerSearchCondition extends PagingCondition {

    /** 前方一致 */
    private String customerCode;

    /** 顧客名または顧客名カナの部分一致 */
    private String customerName;
}
