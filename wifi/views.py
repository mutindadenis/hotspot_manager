from django.shortcuts import render
from django.http import JsonResponse
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from django_daraja.mpesa.core import MpesaClient

from .models import Package, Payment, Voucher, generate_voucher_code

def home(request):
    return render(request, "wifi/home.html")

def help_page(request):
    return render(request, 'wifi/help.html')

def plans(request):
    # Fetch active packages
    packages = Package.objects.filter(is_active=True).order_by('price_ksh')
    
    # Logic to convert small GB values to MB for display
    for pkg in packages:
        if pkg.data_gb == "Unlimited":
            pkg.display_data = "Unlimited Data"
        else:
            try:
                val = float(pkg.data_gb)
                if val < 1:
                    # e.g., 0.2929 -> 300 MB
                    pkg.display_data = f"{int(val * 1024)} MB"
                else:
                    # e.g., 1.0 -> 1.0 GB
                    pkg.display_data = f"{val} GB"
            except (ValueError, TypeError):
                pkg.display_data = f"{pkg.data_gb} GB"

    return render(request, 'wifi/plans.html', {'packages': packages})

@csrf_exempt
def buy_package(request):
    """
    This matches your path('buy/', views.buy_package) in urls.py
    """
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

    # Normalize phone to 254...
    if not phone.startswith('254'):
        phone = '254' + phone.lstrip('0')

    # Create payment record
    payment = Payment.objects.create(
        phone=phone,
        package=package,
        amount=package.price_ksh,
        status="pending"
    )

    # 🔥 DEV MODE - Simulate success if you don't have M-Pesa keys yet
    # Set MPESA_ENABLED = False in settings.py to use this
    if not getattr(settings, 'MPESA_ENABLED', False):
        payment.status = "success"
        payment.save()
        voucher = Voucher.objects.create(
            code=generate_voucher_code(),
            package=package,
            payment=payment
        )
        return JsonResponse({
            "status": "success",
            "message": f"Dev Mode: Payment successful! Voucher: {voucher.code}"
        })

    # 🔴 REAL STK Push (Requires M-Pesa keys in settings.py)
    try:
        cl = MpesaClient()
        callback_url = request.build_absolute_uri('/payment-callback/')
        response = cl.stk_push(
            phone_number=phone,
            amount=int(package.price_ksh),
            account_reference=f"V-{package.name[:12]}",
            transaction_desc=f"{package.name} voucher",
            callback_url=callback_url
        )
        return JsonResponse({
            'status': 'success',
            'message': 'STK Push sent. Enter M-Pesa PIN on your phone.'
        })
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': f"M-Pesa Error: {str(e)}"}, status=400)

def check_connection(request):
    return JsonResponse({"status": "connected", "message": "You are connected to Theedon WiFi"})
