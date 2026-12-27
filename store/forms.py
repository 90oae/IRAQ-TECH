from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Order, Review
class RegisterForm(UserCreationForm):
    email=forms.EmailField(required=False,label='البريد الإلكتروني')
    class Meta: model=User; fields=('username','email','password1','password2')
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw)
        for n,l in [('username','اسم المستخدم'),('password1','كلمة المرور'),('password2','تأكيد كلمة المرور')]: self.fields[n].label=l
class CheckoutForm(forms.ModelForm):
    payment_method=forms.ChoiceField(choices=[('COD','الدفع عند الاستلام'),('ZAINCASH','ZainCash (يتطلب إعداد المفتاح)')],label='طريقة الدفع')
    class Meta:
        model=Order; fields=['customer_name','phone','alternate_phone','governorate','city','area','address','landmark','notes']; labels={'customer_name':'الاسم الكامل','phone':'رقم الهاتف','alternate_phone':'رقم بديل (اختياري)','governorate':'المحافظة','city':'المدينة','area':'المنطقة','address':'العنوان بالتفصيل','landmark':'أقرب نقطة دالة','notes':'ملاحظات الطلب'}; widgets={'address':forms.Textarea(attrs={'rows':3}),'notes':forms.Textarea(attrs={'rows':2})}

class ReviewForm(forms.ModelForm):
    class Meta:
        model=Review; fields=['rating','body']; labels={'rating':'التقييم من 1 إلى 5','body':'مراجعتك'}; widgets={'rating':forms.NumberInput(attrs={'min':1,'max':5}),'body':forms.Textarea(attrs={'rows':3})}
