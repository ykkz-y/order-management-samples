package com.example.ordermanagement.service;

import java.util.List;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import com.example.ordermanagement.mapper.CustomerMapper;
import com.example.ordermanagement.model.Customer;
import com.example.ordermanagement.model.CustomerSearchCondition;
import com.example.ordermanagement.model.PagedResult;

import lombok.RequiredArgsConstructor;

@Service
@RequiredArgsConstructor
public class CustomerService {

    private final CustomerMapper customerMapper;

    public PagedResult<Customer> search(CustomerSearchCondition condition) {
        return new PagedResult<>(customerMapper.search(condition), customerMapper.count(condition), condition);
    }

    public List<Customer> findAll() {
        return customerMapper.findAll();
    }

    public Customer findById(int customerId) {
        return customerMapper.findById(customerId);
    }

    @Transactional
    public void create(Customer customer) {
        ensureCodeIsUnique(customer);
        customerMapper.insert(customer);
    }

    @Transactional
    public void update(Customer customer) {
        ensureCodeIsUnique(customer);
        if (customerMapper.update(customer) == 0) {
            throw new ConcurrencyException();
        }
    }

    @Transactional
    public void delete(int customerId, int version) {
        if (customerMapper.delete(customerId, version) == 0) {
            throw new ConcurrencyException();
        }
    }

    private void ensureCodeIsUnique(Customer customer) {
        if (customerMapper.countByCode(customer.getCustomerCode(), customer.getCustomerId()) > 0) {
            throw new BusinessException("顧客コード「" + customer.getCustomerCode() + "」は既に使用されています。");
        }
    }
}
