# Maintenance Management V2
نظام إدارة الصيانة والتكييف — نسخة تطوير تجارية.

Original project credits: ENG HOUSSAM DAKNO and KHALED AL AOUN (2024). V2 changes include AI-assisted development; original attribution is preserved.

## تشغيل محلي معزول (Python 3.11+)
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
export DJANGO_SECRET_KEY="$(python -c 'import secrets; print(secrets.token_urlsafe(48))')"
export DJANGO_DEBUG=1
python manage.py migrate
python manage.py createsuperuser
python manage.py test
python manage.py runserver
```
افتح http://127.0.0.1:8000/ . SQLite محلية افتراضياً. لا تستخدم قاعدة الإنتاج للاختبارات. أنشئ حساب الفني من الإدارة ثم اربطه بسجل Technician. الموظفون is_staff يديرون السجلات؛ الفني العادي يرى طلباته ويحدث حالتها فقط. التسجيل العام معطل افتراضياً.

## الإنتاج
اضبط DB_ENGINE=mysql وDB_NAME وDB_USER وDB_PASSWORD وDB_HOST وDB_PORT عند الحاجة، وثبّت mysqlclient. اضبط DJANGO_ALLOWED_HOSTS وDJANGO_SECRET_KEY وDJANGO_HTTPS=1 بعد إعداد HTTPS، ثم collectstatic. اختبر النسخ الاحتياطي والترحيلات على نسخة staging أولاً. لا ترفع .env أو قواعد البيانات. لا تعتمد النسخة للإنتاج قبل اختبارات الصلاحيات والتكامل والمراجعة الأمنية. الحذف المتسلسل التاريخي لا يزال موجوداً؛ لا تحذف سجلات حقيقية دون مراجعة.
