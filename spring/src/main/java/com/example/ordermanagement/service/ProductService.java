package com.example.ordermanagement.service;

import java.util.List;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import com.example.ordermanagement.mapper.ProductMapper;
import com.example.ordermanagement.model.PagedResult;
import com.example.ordermanagement.model.Product;
import com.example.ordermanagement.model.ProductSearchCondition;

import lombok.RequiredArgsConstructor;

@Service
@RequiredArgsConstructor
public class ProductService {

    private final ProductMapper productMapper;

    public PagedResult<Product> search(ProductSearchCondition condition) {
        return new PagedResult<>(productMapper.search(condition), productMapper.count(condition), condition);
    }

    public List<Product> findAll() {
        return productMapper.findAll();
    }

    public List<String> findCategories() {
        return productMapper.findCategories();
    }

    public Product findById(int productId) {
        return productMapper.findById(productId);
    }

    @Transactional
    public void create(Product product) {
        ensureCodeIsUnique(product);
        productMapper.insert(product);
    }

    @Transactional
    public void update(Product product) {
        ensureCodeIsUnique(product);
        if (productMapper.update(product) == 0) {
            throw new ConcurrencyException();
        }
    }

    @Transactional
    public void delete(int productId, int version) {
        if (productMapper.delete(productId, version) == 0) {
            throw new ConcurrencyException();
        }
    }

    private void ensureCodeIsUnique(Product product) {
        if (productMapper.countByCode(product.getProductCode(), product.getProductId()) > 0) {
            throw new BusinessException("商品コード「" + product.getProductCode() + "」は既に使用されています。");
        }
    }
}
