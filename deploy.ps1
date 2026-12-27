$ErrorActionPreference = 'Stop'
$python = '.\.venv\Scripts\python.exe'
if (-not (Test-Path $python)) { throw 'لم يتم العثور على البيئة الافتراضية .venv' }
if (-not (Test-Path '.env')) { throw 'أنشئ ملف .env وضع إعدادات الإنتاج قبل النشر' }

Write-Host 'تشغيل فحص إعدادات الإنتاج...'
& $python manage.py check --deploy
Write-Host 'تطبيق migrations...'
& $python manage.py migrate --noinput
Write-Host 'جمع الملفات الثابتة...'
& $python manage.py collectstatic --noinput
Write-Host 'اكتمل تجهيز التطبيق للنشر. استخدم خادم WSGI/ASGI إنتاجي، ولا تستخدم runserver.'
