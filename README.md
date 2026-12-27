# IRAQ TECH STORE

متجر إلكترونيات عربي RTL مبني باستخدام Django، مع كتالوج منتجات، سلة جلسات، طلبات بالدفع عند الاستلام، إدارة مخزون آمنة بالـ transactions، لوحة Django Admin، ومهيأ للاتصال بـ Neon PostgreSQL.

## التشغيل على Windows

1. انسخ `.env.example` إلى `.env` وضع `DATABASE_URL` الخاص بـ Neon. يمكن التشغيل محلياً بدونها أثناء التطوير.
2. شغّل `.\run_project.ps1` من PowerShell.
3. لإنشاء حساب مدير: `.\.venv\Scripts\python.exe manage.py createsuperuser` ثم افتح `/admin/`.

## ملاحظات الإنتاج

لا تضع مفاتيح أو بيانات Neon الحقيقية في Git. اضبط `DEBUG=False` و`ALLOWED_HOSTS` و`CSRF_TRUSTED_ORIGINS` و`SECRET_KEY` القوي و`DATABASE_URL` في بيئة الاستضافة.

لتجهيز نسخة الإنتاج على Windows استخدم:

```powershell
.\deploy.ps1
```

هذا السكربت يفحص إعدادات النشر، يطبق migrations، ويجمع الملفات الثابتة. لا يشغل `runserver` ولا ينشئ بيانات تجريبية.

بعد ذلك شغّل التطبيق خلف خادم إنتاجي يدعم WSGI مثل IIS مع reverse proxy أو خادم الاستضافة الذي تستخدمه. لا تستخدم `python manage.py runserver` في الإنتاج.

قائمة الأمان قبل الإطلاق:

- `DEBUG=False`
- مفتاح `SECRET_KEY` عشوائي وطويل وغير موجود في Git
- `DATABASE_URL` حقيقي ومشفّر عبر SSL
- `ALLOWED_HOSTS` يحتوي النطاقات الفعلية فقط
- `CSRF_TRUSTED_ORIGINS` يحتوي عناوين HTTPS الفعلية فقط
- شهادة HTTPS مفعّلة
- نسخ احتياطي دوري لـ Neon
- إنشاء مستخدم مدير بكلمة مرور قوية وتفعيل MFA من مزود الاستضافة إن توفر

بوابات الدفع الإلكتروني لا تُفعّل تلقائياً. يجب إضافة بيانات التاجر الرسمية من ZainCash أو مزود البوابة العراقية، ثم تطوير/اختبار callback والتحقق من التوقيع قبل تفعيلها. التطبيق حالياً يمنع إعلان نجاح الدفع الإلكتروني ويعرض الدفع عند الاستلام كخيار آمن افتراضي.
