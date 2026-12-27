from django.contrib import admin
from .models import Brand,Category,DeliveryZone,Order,OrderItem,Product,StockMovement,Supplier,Purchase,PurchaseItem,Expense,PaymentTransaction,Shipment,Review
admin.site.site_header='IRAQ TECH STORE'; admin.site.site_title='إدارة المتجر'; admin.site.index_title='لوحة التحكم'
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin): list_display=('name','sku','category','price','stock','is_active'); list_filter=('category','brand','is_active'); search_fields=('name','sku'); prepopulated_fields={'slug':('name',)}
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin): list_display=('order_number','customer_name','total','status','created_at'); list_filter=('status','governorate'); search_fields=('order_number','customer_name','phone')
admin.site.register([Category,Brand,DeliveryZone,StockMovement,OrderItem,Supplier,Purchase,PurchaseItem,Expense,PaymentTransaction,Shipment,Review])
