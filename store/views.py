import uuid
from decimal import Decimal
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.utils.http import url_has_allowed_host_and_scheme
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404,redirect,render
from django.db.models import Sum, Count, F
from django.http import HttpResponse
from .forms import CheckoutForm,RegisterForm,ReviewForm
from .models import Category,DeliveryZone,Order,OrderItem,Product,StockMovement,PaymentTransaction,Review,Expense,Purchase
def cart_rows(request):
    cart=request.session.get('cart',{}); rows=[]; subtotal=Decimal('0')
    for p in Product.objects.filter(id__in=cart.keys(),is_active=True):
        qty=min(int(cart.get(str(p.id),0)),p.stock); line=p.price*qty; subtotal+=line; rows.append({'product':p,'quantity':qty,'line_total':line})
    return rows,subtotal
def home(request): return render(request,'store/home.html',{'featured':Product.objects.filter(is_active=True,is_featured=True)[:8],'latest':Product.objects.filter(is_active=True)[:8],'categories':Category.objects.filter(is_active=True)})
def product_list(request,slug=None):
    qs=Product.objects.filter(is_active=True).select_related('category','brand'); category=None
    if slug: category=get_object_or_404(Category,slug=slug,is_active=True); qs=qs.filter(category=category)
    q=request.GET.get('q','').strip(); sort=request.GET.get('sort','newest')
    if q: qs=qs.filter(Q(name__icontains=q)|Q(sku__icontains=q)|Q(brand__name__icontains=q))
    if sort=='price_low': qs=qs.order_by('price')
    if sort=='price_high': qs=qs.order_by('-price')
    return render(request,'store/product_list.html',{'products':qs,'category':category,'q':q,'sort':sort})
def product_detail(request,slug): return render(request,'store/product_detail.html',{'product':get_object_or_404(Product,slug=slug,is_active=True)})
def cart(request):
    rows,subtotal=cart_rows(request); return render(request,'store/cart.html',{'rows':rows,'subtotal':subtotal})
def safe_quantity(value,default=1):
    try: return max(0,int(value))
    except (TypeError,ValueError): return default
@require_POST
def cart_add(request,product_id):
    p=get_object_or_404(Product,id=product_id,is_active=True); cart=request.session.setdefault('cart',{}); key=str(p.id); qty=min(safe_quantity(cart.get(key,0))+safe_quantity(request.POST.get('quantity',1)),p.stock)
    if qty: cart[key]=qty; request.session.modified=True; messages.success(request,'تمت إضافة المنتج إلى السلة.')
    else: messages.error(request,'المنتج غير متوفر حالياً.')
    next_url=request.POST.get('next')
    if next_url and url_has_allowed_host_and_scheme(next_url,{request.get_host()},require_https=request.is_secure()): return redirect(next_url)
    return redirect('cart')
@require_POST
def cart_update(request,product_id):
    p=get_object_or_404(Product,id=product_id); qty=min(safe_quantity(request.POST.get('quantity',1)),p.stock); cart=request.session.get('cart',{}); key=str(p.id)
    if qty: cart[key]=qty
    else: cart.pop(key,None)
    request.session['cart']=cart; return redirect('cart')
@require_POST
def cart_remove(request,product_id):
    cart=request.session.get('cart',{}); cart.pop(str(product_id),None); request.session['cart']=cart; return redirect('cart')
def checkout(request):
    fee=Decimal('5000')
    rows,subtotal=cart_rows(request)
    if not rows: return redirect('product_list')
    zone=DeliveryZone.objects.filter(is_active=True,governorate=request.POST.get('governorate','')).first()
    if zone: fee=zone.fee
    total=subtotal+fee
    if request.method=='POST':
        form=CheckoutForm(request.POST)
        if form.is_valid():
            if form.cleaned_data['payment_method']!='COD':
                messages.error(request,'بوابة الدفع الإلكتروني غير مهيأة بعد. أضف مفاتيح المزود قبل تفعيلها، أو اختر الدفع عند الاستلام.')
                return render(request,'store/checkout.html',{'form':form,'rows':rows,'subtotal':subtotal,'delivery_fee':fee,'total':total})
            with transaction.atomic():
                locked={p.id:p for p in Product.objects.select_for_update().filter(id__in=[r['product'].id])}
                if any(locked[r['product'].id].stock<r['quantity'] for r in rows): messages.error(request,'تغير المخزون، يرجى مراجعة السلة.'); return redirect('cart')
                order=form.save(commit=False); order.user=request.user if request.user.is_authenticated else None; order.order_number='ITS-'+uuid.uuid4().hex[:10].upper(); order.subtotal=subtotal; order.delivery_fee=fee; order.total=total; order.payment_method=form.cleaned_data['payment_method']; order.save()
                payment_status=PaymentTransaction.Status.PENDING if order.payment_method!='COD' else PaymentTransaction.Status.INITIATED
                PaymentTransaction.objects.create(order=order,provider=order.payment_method,amount=order.total,status=payment_status)
                for r in rows:
                    p=locked[r['product'].id]; OrderItem.objects.create(order=order,product=p,product_name=p.name,quantity=r['quantity'],unit_price=p.price); p.stock-=r['quantity']; p.save(update_fields=['stock']); StockMovement.objects.create(product=p,quantity=-r['quantity'],reason='بيع '+order.order_number,created_by=request.user if request.user.is_authenticated else None)
            request.session['cart']={}; request.session['last_order_number']=order.order_number; return redirect('order_detail',order_number=order.order_number)
    else: form=CheckoutForm()
    return render(request,'store/checkout.html',{'form':form,'rows':rows,'subtotal':subtotal,'delivery_fee':fee,'total':total})
def order_detail(request,order_number):
    order=get_object_or_404(Order.objects.prefetch_related('items'),order_number=order_number)
    allowed=request.user.is_staff or (order.user_id and order.user==request.user) or request.session.get('last_order_number')==order.order_number
    if not allowed: return redirect('home')
    return render(request,'store/order_detail.html',{'order':order})
@login_required
def add_review(request,slug):
    product=get_object_or_404(Product,slug=slug,is_active=True); form=ReviewForm(request.POST or None)
    if request.method=='POST' and form.is_valid():
        Review.objects.update_or_create(product=product,user=request.user,defaults={'rating':form.cleaned_data['rating'],'body':form.cleaned_data['body'],'is_approved':False}); messages.success(request,'تم إرسال مراجعتك للمراجعة.'); return redirect('product_detail',slug=product.slug)
    return render(request,'store/review.html',{'form':form,'product':product})
@login_required
def dashboard(request):
    if not request.user.is_staff: return redirect('home')
    sales=Order.objects.exclude(status__in=[Order.Status.CANCELLED,Order.Status.RETURNED]).aggregate(total=Sum('total'),count=Count('id'))
    context={'sales_total':sales['total'] or 0,'order_count':sales['count'] or 0,'customer_count':Order.objects.values('phone').distinct().count(),'product_count':Product.objects.filter(is_active=True).count(),'low_stock':Product.objects.filter(is_active=True,stock__lte=F('low_stock_threshold')).count(),'recent_orders':Order.objects.all()[:8],'top_products':Product.objects.annotate(sold=Sum('orderitem__quantity')).order_by('-sold')[:5],'expenses':Expense.objects.aggregate(total=Sum('amount'))['total'] or 0,'purchases':Purchase.objects.aggregate(total=Sum('total'))['total'] or 0}
    return render(request,'dashboard/index.html',context)
@login_required
def invoice(request,order_number):
    order=get_object_or_404(Order.objects.prefetch_related('items'),order_number=order_number)
    if not (request.user.is_staff or order.user==request.user): return redirect('home')
    response=HttpResponse(content_type='application/pdf'); response['Content-Disposition']=f'attachment; filename="{order.order_number}.pdf"'
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import A4
    pdf=canvas.Canvas(response,pagesize=A4); pdf.setTitle(order.order_number); pdf.drawString(50,800,'IRAQ TECH STORE'); pdf.drawString(50,780,f'Invoice: {order.order_number}'); pdf.drawString(50,760,f'Customer: {order.customer_name}'); y=720
    for item in order.items.all(): pdf.drawString(50,y,f'{item.product_name} x {item.quantity} - {item.line_total} IQD'); y-=20
    pdf.drawString(50,y-10,f'Total: {order.total} IQD'); pdf.save(); return response
def register(request):
    form=RegisterForm(request.POST or None)
    if request.method=='POST' and form.is_valid(): login(request,form.save()); return redirect('account')
    return render(request,'registration/register.html',{'form':form})
@login_required
def account(request): return render(request,'store/account.html',{'orders':request.user.orders.all()})
