from django.db import models


class Customer(models.Model):
    """顧客マスタ"""

    customer_id = models.AutoField(primary_key=True)
    customer_code = models.CharField(max_length=10, unique=True)
    customer_name = models.CharField(max_length=100)
    customer_kana = models.CharField(max_length=100, null=True, blank=True)
    postal_code = models.CharField(max_length=8, null=True, blank=True)
    address = models.CharField(max_length=200, null=True, blank=True)
    tel = models.CharField(max_length=20, null=True, blank=True)
    email = models.CharField(max_length=100, null=True, blank=True)
    is_deleted = models.BooleanField(default=False)
    # 楽観的排他制御用のバージョン番号
    version = models.IntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'm_customer'

    def __str__(self):
        return f'{self.customer_code} {self.customer_name}'


class Product(models.Model):
    """商品マスタ"""

    product_id = models.AutoField(primary_key=True)
    product_code = models.CharField(max_length=10, unique=True)
    product_name = models.CharField(max_length=100)
    category = models.CharField(max_length=50, null=True, blank=True)
    unit_price = models.DecimalField(max_digits=12, decimal_places=0)
    is_deleted = models.BooleanField(default=False)
    version = models.IntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'm_product'

    def __str__(self):
        return f'{self.product_code} {self.product_name}'


class OrderStatus(models.IntegerChoices):
    """受注ステータス"""

    RECEIVED = 0, '受注'
    SHIPPED = 1, '出荷済'
    CANCELLED = 9, 'キャンセル'


class Order(models.Model):
    """受注（ヘッダ）"""

    order_id = models.AutoField(primary_key=True)
    order_no = models.CharField(max_length=20, unique=True)
    order_date = models.DateField(db_index=True)
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, db_column='customer_id')
    status = models.IntegerField(choices=OrderStatus, default=OrderStatus.RECEIVED)
    sub_total = models.DecimalField(max_digits=14, decimal_places=0)
    tax_amount = models.DecimalField(max_digits=14, decimal_places=0)
    total_amount = models.DecimalField(max_digits=14, decimal_places=0)
    remarks = models.CharField(max_length=500, null=True, blank=True)
    version = models.IntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 't_order'
        constraints = [
            models.CheckConstraint(condition=models.Q(status__in=[0, 1, 9]), name='ck_t_order_status'),
        ]

    @property
    def status_name(self):
        return self.get_status_display()

    @property
    def can_edit(self):
        return self.status == OrderStatus.RECEIVED


class OrderDetail(models.Model):
    """受注明細"""

    order = models.ForeignKey(Order, on_delete=models.CASCADE, db_column='order_id', related_name='details')
    row_no = models.IntegerField()
    product = models.ForeignKey(Product, on_delete=models.PROTECT, db_column='product_id')
    unit_price = models.DecimalField(max_digits=12, decimal_places=0)
    quantity = models.IntegerField()
    amount = models.DecimalField(max_digits=14, decimal_places=0)

    class Meta:
        db_table = 't_order_detail'
        ordering = ['row_no']
        constraints = [
            models.UniqueConstraint(fields=['order', 'row_no'], name='uq_t_order_detail_row'),
        ]
