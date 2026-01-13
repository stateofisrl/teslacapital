"""
Deposits URLs.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import DepositViewSet, CryptoWalletViewSet
from .nowpayments_views import (
    create_nowpayment,
    check_payment_status,
    nowpayments_callback,
    get_available_cryptocurrencies,
    get_crypto_estimate
)

router = DefaultRouter()
router.include_format_suffixes = False  # Prevent duplicate converter registration
router.register(r'wallets', CryptoWalletViewSet, basename='wallet')
router.register(r'', DepositViewSet, basename='deposit')

urlpatterns = [
    # NOWPayments endpoints
    path('nowpayments/create/', create_nowpayment, name='nowpayments-create'),
    path('nowpayments/status/<int:payment_id>/', check_payment_status, name='nowpayments-status'),
    path('nowpayments/callback/', nowpayments_callback, name='nowpayments-callback'),
    path('nowpayments/currencies/', get_available_cryptocurrencies, name='nowpayments-currencies'),
    path('nowpayments/estimate/', get_crypto_estimate, name='nowpayments-estimate'),
    
    # Regular deposit endpoints
    path('', include(router.urls)),
]
