from pathlib import Path
import os

# بناء المسارات داخل المشروع.
BASE_DIR = Path(__file__).resolve().parent.parent

# إعدادات سريعة للتطوير.
SECRET_KEY = os.environ['DJANGO_SECRET_KEY']

DEBUG = os.getenv('DJANGO_DEBUG', '0') == '1'
ALLOWED_HOSTS = os.getenv('DJANGO_ALLOWED_HOSTS', 'localhost,127.0.0.1').split(',')
ALLOW_PUBLIC_REGISTRATION = os.getenv('ALLOW_PUBLIC_REGISTRATION', '0') == '1'

# تعريف التطبيقات
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'core',  # إضافة التطبيق الجديد
    'admin_interface',  # إضافة مكتبة admin-interface
    'colorfield',  # إضافة colorfield هنا
]

AUTH_USER_MODEL = 'core.CustomUser'  # تعيين نموذج المستخدم المخصص

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'django.middleware.locale.LocaleMiddleware',  # تأكد من إضافة هذا السطر
]

ROOT_URLCONF = 'maintenance_management.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],  # إضافة مسار القوالب المخصصة
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'maintenance_management.wsgi.application'

# إعدادات قاعدة البيانات
DATABASES = {'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': BASE_DIR / 'db.sqlite3'}}
if os.getenv('DB_ENGINE') == 'mysql':
    DATABASES = {'default': {'ENGINE': 'django.db.backends.mysql', 'NAME': os.environ['DB_NAME'], 'USER': os.environ['DB_USER'], 'PASSWORD': os.environ['DB_PASSWORD'], 'HOST': os.environ['DB_HOST'], 'PORT': os.getenv('DB_PORT', '3306'), 'OPTIONS': {'init_command': "SET sql_mode='STRICT_TRANS_TABLES'"}}}

# إعدادات البريد الإلكتروني
EMAIL_BACKEND = os.getenv('EMAIL_BACKEND', 'django.core.mail.backends.console.EmailBackend')
EMAIL_HOST = os.getenv('EMAIL_HOST', 'localhost')
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = os.getenv('EMAIL_HOST_USER', '')
EMAIL_HOST_PASSWORD = os.getenv('EMAIL_HOST_PASSWORD', '')
DEFAULT_FROM_EMAIL = os.getenv('DEFAULT_FROM_EMAIL', 'webmaster@localhost')

# التحقق من كلمات المرور
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

# الدولية (Internationalization)
LANGUAGE_CODE = 'ar'  # تعيين اللغة إلى العربية
TIME_ZONE = 'Asia/Riyadh'  # تعيين المنطقة الزمنية إلى الرياض
USE_I18N = True
USE_TZ = True

# إعدادات تسجيل الدخول
LOGIN_REDIRECT_URL = 'maintenance_requests'  # إعادة التوجيه إلى صفحة طلبات الصيانة
LOGOUT_REDIRECT_URL = 'home'  # إعادة التوجيه بعد تسجيل الخروج

# إعدادات الملفات الثابتة
STATIC_URL = '/static/'
STATICFILES_DIRS = [
    BASE_DIR / 'static',
    BASE_DIR / 'core/static',
]  

# إعدادات الوسائط (Media)
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'  # مسار حفظ الملفات المرفوعة

# نوع حقل المفتاح الأساسي الافتراضي
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

STATIC_ROOT = BASE_DIR / 'staticfiles'
LOGIN_URL = 'login'
SECURE_SSL_REDIRECT = os.getenv('DJANGO_HTTPS', '0') == '1'
SESSION_COOKIE_SECURE = SECURE_SSL_REDIRECT
CSRF_COOKIE_SECURE = SECURE_SSL_REDIRECT
SECURE_HSTS_SECONDS = 31536000 if SECURE_SSL_REDIRECT else 0
