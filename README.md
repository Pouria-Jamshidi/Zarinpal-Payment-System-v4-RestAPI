[English](#zarinpal-payment-system-v4-api)  
[فارسی](#درگاه-پرداخت-زرین-پال-برای-جنگو)

# ZarinPal Payment System (v4 api)

Current ZarinPal examples found on official website uses the old WebGate API. ZarinPal has moved to its newer REST API v4, so many old Django/Python examples no longer work correctly.

This repository provides an updated reference implementation for integrating ZarinPal REST API v4 with Django.

It can be used to:

- Integrate ZarinPal into a Django project.
- Create payment requests.
- Redirect users to the ZarinPal payment page.
- Receive ZarinPal's callback.
- Verify payments through the v4 API.
- Use ZarinPal's sandbox environment during development.

## Requirements

1. installing `requests`

```bash
python -m pip install requests
```

2. Adding `MERCHANT` and `SANDBOX` in settings.py

```python
SANDBOX = True
MERCHANT = "00000000-0000-0000-0000-000000000000"
```

> This merchant code is for sandbox mode only, use your own merchant code and use it in a `.env` file for proper security.

# درگاه پرداخت زرین پال برای جنگو

بسیاری از نمونه‌کدهای موجود در سایت رسمی زرین‌پال از **WebGate API** قدیمی استفاده می‌کنند. زرین‌پال اکنون از **REST API v4** استفاده می‌کند، بنابراین بسیاری از نمونه‌کدهای قدیمی Django/Python دیگر به‌درستی کار نمی‌کنند.

این repository یک پیاده‌سازی به‌روز برای استفاده از **REST API v4 زرین‌پال** در Django ارائه می‌دهد.

این پروژه می‌تواند برای موارد زیر استفاده شود:

- اتصال زرین‌پال به پروژه Django
- ایجاد درخواست پرداخت
- انتقال کاربر به صفحه پرداخت زرین‌پال
- دریافت callback زرین‌پال
- تأیید پرداخت از طریق API v4
- استفاده از sandbox زرین‌پال برای توسعه و تست

## پیش نیازها

1. نصب `requests`

```bash
python -m pip install requests
```

2. اضافه کردن `MERCHANT` و `SANDBOX` در `settings.py`

```python
SANDBOX = True
MERCHANT = "00000000-0000-0000-0000-000000000000"
```

> مقدار `MERCHANT` بالا فقط برای نمونه و sandbox است. برای استفاده واقعی، merchant code خودتان را قرار دهید و برای امنیت بیشتر آن را در فایل `.env` نگهداری کنید.
