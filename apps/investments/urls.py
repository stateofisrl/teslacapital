"""
Investment URLs.
"""

# Patch DRF converter registration
import django.urls.converters as converters_module
if not hasattr(converters_module, '_drf_patched'):
    _orig_reg = converters_module.register_converter
    def _patched_register(converter, type_name=""):
        try:
            _orig_reg(converter, type_name)
        except ValueError as e:
            if "already registered" not in str(e):
                raise
    converters_module.register_converter = _patched_register
    converters_module._drf_patched = True

"""
Investment URLs.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import InvestmentPlanViewSet, UserInvestmentViewSet

router = DefaultRouter()
router.include_format_suffixes = False  # Prevent duplicate converter registration
router.register(r'plans', InvestmentPlanViewSet, basename='plan')
router.register(r'my-investments', UserInvestmentViewSet, basename='user-investment')

urlpatterns = [
    path('', include(router.urls)),
]
