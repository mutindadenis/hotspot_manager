from django.shortcuts import render
from django.http import JsonResponse
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from django_daraja.mpesa.core import MpesaClient

from .models import Package, Payment, Voucher, generate_voucher_code


# ----------------------------
# Home & Info Pages
# ----------------------------
def home(request):
    return render(request, "wifi/home.html")


def help_page(request):
    return render(request, 'wifi/help.html')


# ----------------------------
# Plans Page
# ----------------------------
# ----------------------------
# Plans Page
# ----------------------------
def plans(request):
    packages = Package.objects.filter(is_active=True).order_by('price_ksh')

    return render(request, 'wifi/plans.html', {'packages': packages})


# ----------------------------
# Buy Package (Mock + STK)
# ----------------------------
@csrf_exempt
def buy(request):
    if request.method != 'POST':
        return JsonResponse({'status': 'error', 'message': 'Method not allowed'}, status=405)

    phone = request.POST.get('phone')
    package_id = request.POST.get('package_id')

    if not phone or not package_id:
        return JsonResponse({'status': 'error', 'message': 'Missing package or phone'}, status=400)

    try:
        package = Package.objects.get(id=package_id)
    except Package.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Invalid package'}, status=400)

    # Normalize phone number
    if not phone.startswith('254'):
        phone = '254' + phone.lstrip('0')

    # Create payment record
    payment = Payment.objects.create(
        phone=phone,
        package=package,
        amount=package.price_ksh,
        status="pending"
    )

    # 🔥 DEV MODE — simulate success and create voucher
    if not settings.MPESA_ENABLED:
        payment.status = "success"
        payment.save()

        voucher = Voucher.objects.create(
            code=generate_voucher_code(),

            package=package,
            payment=payment
        )

        return JsonResponse({
            "status": "success",
            "message": f"Payment simulated. Voucher: {voucher.code}"
        })

    # 🔴 REAL STK Push
    try:
        cl = MpesaClient()
        callback_url = request.build_absolute_uri('/payment-callback/')

        response = cl.stk_push(
            phone_number=phone,
            amount=package.price_ksh,
            account_reference=f"V-{package.name}",
            transaction_desc=f"{package.name} voucher",
            callback_url=callback_url
        )

        # Store pending info in session
        request.session['pending'] = {
            'package_id': package.id,
            'phone': phone,
            'checkout_id': response['CheckoutRequestID']
        }

        return JsonResponse({
            'status': 'success',
            'message': 'STK Push sent. Complete payment on your phone.'
        })
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)


# ----------------------------
# Check Network / Connection
# ----------------------------
def check_connection(request):
    """
    Simple network status check.
    You can later connect to MikroTik here.
    """
    return JsonResponse({
        "status": "connected",
        "message": "You are connected to Theedon WiFi"
    })


# ----------------------------
# Check Voucher
# ----------------------------
def check_voucher(request):
    """
    Placeholder: Replace with actual logic to check active vouchers for user/device
    """
    has_active_voucher = False
    return JsonResponse({
        "active": has_active_voucher
    })