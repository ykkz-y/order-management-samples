package com.example.ordermanagement.mapper;

import java.util.List;

import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;

import com.example.ordermanagement.model.Product;
import com.example.ordermanagement.model.ProductSearchCondition;

/** 商品マスタのデータアクセス（mapper/ProductMapper.xml） */
@Mapper
public interface ProductMapper {

    List<Product> search(ProductSearchCondition condition);

    int count(ProductSearchCondition condition);

    List<Product> findAll();

    List<String> findCategories();

    Product findById(int productId);

    /** コード重複チェック用（excludeProductId 自身は除外） */
    int countByCode(@Param("productCode") String productCode, @Param("excludeProductId") int excludeProductId);

    /** 採番された商品IDは product.productId に設定される */
    int insert(Product product);

    /** @return 更新件数（0 の場合は排他エラー） */
    int update(Product product);

    int delete(@Param("productId") int productId, @Param("version") int version);
}
