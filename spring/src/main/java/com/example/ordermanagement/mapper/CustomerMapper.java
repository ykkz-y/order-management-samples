package com.example.ordermanagement.mapper;

import java.util.List;

import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;

import com.example.ordermanagement.model.Customer;
import com.example.ordermanagement.model.CustomerSearchCondition;

/** 顧客マスタのデータアクセス（mapper/CustomerMapper.xml） */
@Mapper
public interface CustomerMapper {

    List<Customer> search(CustomerSearchCondition condition);

    int count(CustomerSearchCondition condition);

    List<Customer> findAll();

    Customer findById(int customerId);

    /** コード重複チェック用（excludeCustomerId 自身は除外） */
    int countByCode(@Param("customerCode") String customerCode, @Param("excludeCustomerId") int excludeCustomerId);

    /** 採番された顧客IDは customer.customerId に設定される */
    int insert(Customer customer);

    /** @return 更新件数（0 の場合は排他エラー） */
    int update(Customer customer);

    int delete(@Param("customerId") int customerId, @Param("version") int version);
}
