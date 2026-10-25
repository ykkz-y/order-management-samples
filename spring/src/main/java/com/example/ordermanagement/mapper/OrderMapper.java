package com.example.ordermanagement.mapper;

import java.time.LocalDate;
import java.util.List;

import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;

import com.example.ordermanagement.model.DashboardSummary;
import com.example.ordermanagement.model.Order;
import com.example.ordermanagement.model.OrderDetail;
import com.example.ordermanagement.model.OrderSearchCondition;

/** 受注のデータアクセス（mapper/OrderMapper.xml） */
@Mapper
public interface OrderMapper {

    List<Order> search(OrderSearchCondition condition);

    int count(OrderSearchCondition condition);

    Order findById(int orderId);

    List<OrderDetail> findDetails(int orderId);

    List<Order> findRecent();

    DashboardSummary getDashboardSummary(@Param("monthStart") LocalDate monthStart,
            @Param("nextMonthStart") LocalDate nextMonthStart);

    /** 採番された受注IDは order.orderId に設定される */
    int insert(Order order);

    int insertDetail(OrderDetail detail);

    /** @return 更新件数（0 の場合は排他エラーまたは変更不可のステータス） */
    int update(Order order);

    int updateStatus(@Param("orderId") int orderId, @Param("version") int version, @Param("status") int status);

    int deleteDetails(int orderId);
}
