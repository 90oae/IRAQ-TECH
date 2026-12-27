from django.conf import settings
from django.db import models
from django.urls import reverse

class Category(models.Model):
    name=models.CharField(max_length=120); slug=models.SlugField(unique=True); icon=models.CharField(max_length=40,default='▦'); is_active=models.BooleanField(default=True)
    class Meta: ordering=['name']
    def __str__(self): return self.name
class Brand(models.Model):
    name=models.CharField(max_length=100); slug=models.SlugField(unique=True)
    def __str__(self): return self.name
class Product(models.Model):
    category=models.ForeignKey(Category,on_delete=models.PROTECT,related_name='products'); brand=models.ForeignKey(Brand,on_delete=models.PROTECT,related_name='products',null=True,blank=True)
    name=models.CharField(max_length=220); slug=models.SlugField(unique=True); sku=models.CharField(max_length=60,unique=True); description=models.TextField(blank=True); specifications=models.JSONField(default=dict,blank=True); image=models.FileField(upload_to='products/',blank=True)
    price=models.DecimalField(max_digits=12,decimal_places=0); compare_at_price=models.DecimalField(max_digits=12,decimal_places=0,null=True,blank=True); cost_price=models.DecimalField(max_digits=12,decimal_places=0,default=0); stock=models.PositiveIntegerField(default=0); low_stock_threshold=models.PositiveIntegerField(default=3); is_featured=models.BooleanField(default=False); is_active=models.BooleanField(default=True); created_at=models.DateTimeField(auto_now_add=True)
    class Meta: ordering=['-created_at']; indexes=[models.Index(fields=['is_active','-created_at']),models.Index(fields=['category','is_active'])]
    def __str__(self): return self.name
    def get_absolute_url(self): return reverse('product_detail',args=[self.slug])
    @property
    def discount_percent(self): return round((1-self.price/self.compare_at_price)*100) if self.compare_at_price and self.compare_at_price>self.price else 0
    @property
    def in_stock(self): return self.stock>0
class DeliveryZone(models.Model):
    governorate=models.CharField(max_length=100); zone=models.CharField(max_length=120,blank=True); fee=models.DecimalField(max_digits=10,decimal_places=0); estimated_days=models.PositiveSmallIntegerField(default=2); is_active=models.BooleanField(default=True)
    def __str__(self): return self.governorate
class Order(models.Model):
    class Status(models.TextChoices):
        NEW='NEW','جديد'; PENDING='PENDING','قيد المراجعة'; CONFIRMED='CONFIRMED','مؤكد'; PROCESSING='PROCESSING','قيد التجهيز'; SHIPPED='SHIPPED','تم الشحن'; DELIVERED='DELIVERED','تم التسليم'; CANCELLED='CANCELLED','ملغى'; RETURNED='RETURNED','مرتجع'
    user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.SET_NULL,null=True,blank=True,related_name='orders'); order_number=models.CharField(max_length=24,unique=True); customer_name=models.CharField(max_length=150); phone=models.CharField(max_length=30); alternate_phone=models.CharField(max_length=30,blank=True); governorate=models.CharField(max_length=100); city=models.CharField(max_length=100); area=models.CharField(max_length=120); address=models.TextField(); landmark=models.CharField(max_length=200,blank=True); subtotal=models.DecimalField(max_digits=12,decimal_places=0); discount=models.DecimalField(max_digits=12,decimal_places=0,default=0); delivery_fee=models.DecimalField(max_digits=12,decimal_places=0,default=0); total=models.DecimalField(max_digits=12,decimal_places=0); status=models.CharField(max_length=20,choices=Status.choices,default=Status.NEW); payment_method=models.CharField(max_length=30,default='COD'); notes=models.TextField(blank=True); created_at=models.DateTimeField(auto_now_add=True); updated_at=models.DateTimeField(auto_now=True)
    class Meta: ordering=['-created_at']
    def __str__(self): return self.order_number
class OrderItem(models.Model):
    order=models.ForeignKey(Order,on_delete=models.CASCADE,related_name='items'); product=models.ForeignKey(Product,on_delete=models.PROTECT); product_name=models.CharField(max_length=220); quantity=models.PositiveIntegerField(); unit_price=models.DecimalField(max_digits=12,decimal_places=0)
    @property
    def line_total(self): return self.quantity*self.unit_price
class StockMovement(models.Model):
    product=models.ForeignKey(Product,on_delete=models.CASCADE,related_name='stock_movements'); quantity=models.IntegerField(); reason=models.CharField(max_length=200); created_by=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.SET_NULL,null=True,blank=True); created_at=models.DateTimeField(auto_now_add=True)

class Supplier(models.Model):
    name=models.CharField(max_length=160); phone=models.CharField(max_length=30,blank=True); address=models.TextField(blank=True); contact_info=models.TextField(blank=True); notes=models.TextField(blank=True); is_active=models.BooleanField(default=True); created_at=models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.name

class Purchase(models.Model):
    supplier=models.ForeignKey(Supplier,on_delete=models.PROTECT,related_name='purchases'); invoice_number=models.CharField(max_length=80,unique=True); total=models.DecimalField(max_digits=12,decimal_places=0,default=0); paid=models.DecimalField(max_digits=12,decimal_places=0,default=0); purchased_at=models.DateTimeField(auto_now_add=True); notes=models.TextField(blank=True); received=models.BooleanField(default=False)
    def __str__(self): return self.invoice_number

class PurchaseItem(models.Model):
    purchase=models.ForeignKey(Purchase,on_delete=models.CASCADE,related_name='items'); product=models.ForeignKey(Product,on_delete=models.PROTECT); quantity=models.PositiveIntegerField(); unit_cost=models.DecimalField(max_digits=12,decimal_places=0)
    @property
    def line_total(self): return self.quantity*self.unit_cost

class Expense(models.Model):
    category=models.CharField(max_length=100); amount=models.DecimalField(max_digits=12,decimal_places=0); description=models.TextField(blank=True); incurred_at=models.DateField(auto_now_add=True); created_by=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.SET_NULL,null=True,blank=True)
    def __str__(self): return f'{self.category} - {self.amount}'

class PaymentTransaction(models.Model):
    class Provider(models.TextChoices): COD='COD','الدفع عند الاستلام'; ZAIN='ZAINCASH','ZainCash'; IRAQI='IRAQI_GATEWAY','بوابة عراقية'
    class Status(models.TextChoices): INITIATED='INITIATED','بدأ'; PENDING='PENDING','قيد الانتظار'; PAID='PAID','مدفوع'; FAILED='FAILED','فشل'; REFUNDED='REFUNDED','مسترجع'
    order=models.ForeignKey(Order,on_delete=models.CASCADE,related_name='payments'); provider=models.CharField(max_length=30,choices=Provider.choices); amount=models.DecimalField(max_digits=12,decimal_places=0); status=models.CharField(max_length=20,choices=Status.choices,default=Status.INITIATED); reference=models.CharField(max_length=160,blank=True); raw_response=models.JSONField(default=dict,blank=True); created_at=models.DateTimeField(auto_now_add=True); updated_at=models.DateTimeField(auto_now=True)

class Shipment(models.Model):
    class Status(models.TextChoices): READY='READY','جاهز'; SHIPPED='SHIPPED','تم الشحن'; IN_TRANSIT='IN_TRANSIT','قيد التوصيل'; DELIVERED='DELIVERED','تم التسليم'; RETURNED='RETURNED','مرتجع'
    order=models.OneToOneField(Order,on_delete=models.CASCADE,related_name='shipment'); carrier=models.CharField(max_length=100,blank=True); tracking_number=models.CharField(max_length=120,blank=True); status=models.CharField(max_length=20,choices=Status.choices,default=Status.READY); estimated_delivery=models.DateField(null=True,blank=True); notes=models.TextField(blank=True); updated_at=models.DateTimeField(auto_now=True)

class Review(models.Model):
    product=models.ForeignKey(Product,on_delete=models.CASCADE,related_name='reviews'); user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='reviews'); rating=models.PositiveSmallIntegerField(); body=models.TextField(blank=True); is_approved=models.BooleanField(default=False); created_at=models.DateTimeField(auto_now_add=True)
    class Meta: constraints=[models.UniqueConstraint(fields=['product','user'],name='one_review_per_user_product')]; ordering=['-created_at']
