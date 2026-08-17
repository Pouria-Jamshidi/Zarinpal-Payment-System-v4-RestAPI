from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import redirect
import requests


# ============================================================
# ZarinPal configuration
# ============================================================
if settings.SANDBOX:
    ZP_API_REQUEST = "https://sandbox.zarinpal.com/pg/v4/payment/request.json"
    ZP_API_VERIFY = "https://sandbox.zarinpal.com/pg/v4/payment/verify.json"
    ZP_API_STARTPAY = "https://sandbox.zarinpal.com/pg/StartPay/"
else:
    ZP_API_REQUEST = "https://api.zarinpal.com/pg/v4/payment/request.json"
    ZP_API_VERIFY = "https://api.zarinpal.com/pg/v4/payment/verify.json"
    ZP_API_STARTPAY = "https://www.zarinpal.com/pg/StartPay/"


amount = 1000  # Rial
description = "توضیحات مربوط به تراکنش را در این قسمت وارد کنید"
phone = "YOUR_PHONE_NUMBER"

# This must point to your Django callback URL.
CallbackURL = "http://127.0.0.1:8000/sales/verify/"

# ============================================================
# Payment request helper
# ============================================================
def create_payment():
    """
    Sends a payment request to ZarinPal and returns a Python dictionary.
    This function is NOT a Django view.
    """

    data = {
        "merchant_id": settings.MERCHANT,
        "amount": amount,
        "description": description,
        "callback_url": CallbackURL,
        "metadata": {
            "mobile": phone,
        },
    }

    try:
        response = requests.post(
            ZP_API_REQUEST,
            json=data,
            timeout=10,
        )

        result = response.json()

        # ====================================================
        # HTTP error
        # ====================================================
        if response.status_code != 200:
            return {
                "status": False,
                "code": response.status_code,
                "message": result.get("errors", {}).get(
                    "message",
                    "درخواست به زرین پال ناموفق بود.",
                ),
            }

        # ====================================================
        # ZarinPal API error
        # ====================================================
        if result.get("errors"):
            return {
                "status": False,
                "code": result["errors"].get("code"),
                "message": result["errors"].get(
                    "message",
                    "زرین پال یک خطا برگرداند.",
                ),
            }

        data_response = result.get("data", {})

        # ====================================================
        # Successful payment request
        # ====================================================
        if data_response.get("code") == 100:
            authority = data_response["authority"]

            return {
                "status": True,
                "url": ZP_API_STARTPAY + authority,
                "authority": authority,
            }

        # ====================================================
        # Unexpected response
        # ====================================================
        return {
            "status": False,
            "code": data_response.get("code"),
            "message": data_response.get(
                "message",
                "پاسخ ناشناخته‌ای از زرین پال دریافت شد.",
            ),
        }

    except requests.exceptions.Timeout:
        return {
            "status": False,
            "code": "timeout",
            "message": "زمان اتصال به زرین پال به پایان رسید.",
        }

    except requests.exceptions.ConnectionError:
        return {
            "status": False,
            "code": "connection_error",
            "message": "امکان برقراری اتصال با زرین پال وجود نداشت.",
        }

    except ValueError:
        return {
            "status": False,
            "code": "invalid_json",
            "message": "زرین پال یک پاسخ JSON نامعتبر برگرداند.",
        }

# ============================================================
# Django view: start payment
# ============================================================
def send_request(request):
    """
    Django view that starts a ZarinPal payment.
    """

    result = create_payment()

    if result["status"]:
        return redirect(result["url"])

    return JsonResponse(
        result,
        status=400,
    )

# ============================================================
# Payment verification helper
# ============================================================
def verify_payment(authority):
    """
    Sends the payment verification request to ZarinPal.

    This is a helper function, NOT a Django view.
    """

    data = {
        "merchant_id": settings.MERCHANT,
        "amount": amount,
        "authority": authority,
    }

    try:
        response = requests.post(
            ZP_API_VERIFY,
            json=data,
            timeout=10,
        )

        result = response.json()

        # ====================================================
        # HTTP error
        # ====================================================

        if response.status_code != 200:
            return {
                "status": False,
                "code": response.status_code,
                "message": result.get("errors", {}).get(
                    "message",
                    "درخواست تأیید پرداخت به زرین پال ناموفق بود.",
                ),
            }

        # ====================================================
        # ZarinPal API error
        # ====================================================

        if result.get("errors"):
            return {
                "status": False,
                "code": result["errors"].get("code"),
                "message": result["errors"].get(
                    "message",
                    "زرین پال یک خطا برگرداند.",
                ),
            }

        # ====================================================
        # Verification result
        # ====================================================

        data_response = result.get("data", {})

        code = data_response.get("code")

        # 100 = payment verified successfully
        # 101 = payment was already verified
        if code in (100, 101):

            return {
                "status": True,
                "code": code,
                "RefID": data_response.get("ref_id"),
            }

        # ====================================================
        # Verification failed
        # ====================================================

        return {
            "status": False,
            "code": code,
            "message": data_response.get(
                "message",
                "تأیید پرداخت ناموفق بود.",
            ),
        }

    except requests.exceptions.Timeout:

        return {
            "status": False,
            "code": "timeout",
            "message": "زمان اتصال به زرین پال به پایان رسید.",
        }

    except requests.exceptions.ConnectionError:

        return {
            "status": False,
            "code": "connection_error",
            "message": "امکان برقراری اتصال با زرین پال وجود نداشت.",
        }

    except ValueError:

        return {
            "status": False,
            "code": "invalid_json",
            "message": "زرین پال یک پاسخ JSON نامعتبر برگرداند.",
        }


# ============================================================
# Django view: ZarinPal callback
# ============================================================

def verify(request):
    """
    Django view that receives ZarinPal's callback.

    ZarinPal redirects the browser to:

        /sales/verify/?Authority=...&Status=OK
    """

    authority = request.GET.get("Authority")
    status = request.GET.get("Status")

    # ====================================================
    # User cancelled or payment was not successful
    # ====================================================

    if status != "OK":
        return JsonResponse(
            {
                "status": False,
                "message": "پرداخت لغو شد یا با موفقیت انجام نشد.",
                "zarinpal_status": status,
            },
            status=400,
        )

    # ====================================================
    # Missing authority
    # ====================================================
    if not authority:
        return JsonResponse(
            {
                "status": False,
                "message": "شناسه پرداخت (Authority) ارسال نشده است.",
            },
            status=400,
        )

    # ====================================================
    # Verify payment with ZarinPal
    # ====================================================

    result = verify_payment(authority)

    # ====================================================
    # Verification successful
    # ====================================================

    if result["status"]:
        return JsonResponse(
            {
                "status": True,
                "message": "پرداخت با موفقیت تأیید شد.",
                "authority": authority,
                "ref_id": result["RefID"],
                "verification_code": result["code"],
            }
        )

    # ====================================================
    # Verification failed
    # ====================================================

    return JsonResponse(
        {
            "status": False,
            "message": result.get(
                "message",
                "تأیید پرداخت ناموفق بود.",
            ),
            "code": result.get("code"),
            "authority": authority,
        },
        status=400,
    )