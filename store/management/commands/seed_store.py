from django.core.management.base import BaseCommand
from store.models import Brand,Category,DeliveryZone,Product
class Command(BaseCommand):
    def handle(self,*args,**kwargs):
        for name,slug,icon in [('الهواتف','phones','▣'),('اللابتوبات','laptops','▤'),('الإكسسوارات','accessories','⌁'),('أجهزة الألعاب','gaming','◈')]: Category.objects.get_or_create(slug=slug,defaults={'name':name,'icon':icon})
        brands=[Brand.objects.get_or_create(slug=s,defaults={'name':n})[0] for n,s in [('Apple','apple'),('Samsung','samsung'),('Lenovo','lenovo'),('Anker','anker')]]
        data=[('آيفون 15 برو','iphone-15-pro','ITS-IP15P','الهواتف',0,1599000,1699000,8),('Galaxy S24 Ultra','galaxy-s24-ultra','ITS-GS24U','الهواتف',1,1299000,1399000,6),('Lenovo IdeaPad Slim 5','lenovo-ideapad-slim-5','ITS-LS5','اللابتوبات',2,899000,949000,4),('شاحن Anker سريع 65W','anker-65w','ITS-A65','الإكسسوارات',3,45000,None,20)]
        for n,s,sku,c,bi,price,compare,stock in data: Product.objects.get_or_create(sku=sku,defaults={'name':n,'slug':s,'category':Category.objects.get(name=c),'brand':brands[bi],'price':price,'compare_at_price':compare,'stock':stock,'is_featured':True,'description':'منتج أصلي بضمان المتجر وشحن سريع داخل العراق.','specifications':{'الضمان':'سنة كاملة','الحالة':'جديد'}})
        for gov,fee in [('بغداد',5000),('البصرة',8000),('أربيل',8000),('النجف',6000),('نينوى',7000)]: DeliveryZone.objects.get_or_create(governorate=gov,defaults={'fee':fee,'estimated_days':2})
        self.stdout.write(self.style.SUCCESS('تم تجهيز بيانات المتجر التجريبية.'))
