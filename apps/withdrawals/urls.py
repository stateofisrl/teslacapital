"""
Withdrawals URLs.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import WithdrawalViewSet

router = DefaultRouter()
router.include_format_suffixes = False  # Prevent duplicate converter registration
router.register(r'', WithdrawalViewSet, basename='withdrawal')

urlpatterns = [
    path('', include(router.urls)),
]
