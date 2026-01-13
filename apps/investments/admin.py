"""
Investment admin configuration.
"""

from django.contrib import admin
from django.utils.html import format_html
from .models import InvestmentPlan, UserInvestment


@admin.register(InvestmentPlan)
class InvestmentPlanAdmin(admin.ModelAdmin):
    list_display = ['name', 'order', 'investment_range', 'roi_percentage', 'duration_days', 'is_active']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'description']
    ordering = ['order', 'minimum_investment']
    list_editable = ['order']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'is_active')
        }),
        ('Investment Range', {
            'fields': ('minimum_investment', 'maximum_investment'),
            'description': 'Set the investment range for this plan. Maximum of one plan should equal minimum of the next plan for sequential ranges.'
        }),
        ('Returns & Duration', {
            'fields': ('roi_percentage', 'duration_days')
        }),
    )
    
    def investment_range(self, obj):
        """Display investment range in admin list."""
        min_display = "${:,.2f}".format(obj.minimum_investment)
        max_display = "${:,.2f}".format(obj.maximum_investment) if obj.maximum_investment else "Unlimited"
        return format_html(
            '<span style="color: #374151; font-weight: 600;">{} - {}</span>',
            min_display,
            max_display
        )
    investment_range.short_description = 'Investment Range'
    
    def save_model(self, request, obj, form, change):
        """Auto-set sequential ranges if needed."""
        # Get the previous plan by order
        prev_plan = InvestmentPlan.objects.filter(
            order__lt=obj.order
        ).order_by('-order').first()
        
        # If there's a previous plan and current plan's min doesn't match prev max
        if prev_plan and prev_plan.maximum_investment:
            # Suggest setting min to prev max
            if obj.minimum_investment != prev_plan.maximum_investment:
                # You can add a message here if needed
                pass
        
        super().save_model(request, obj, form, change)


@admin.register(UserInvestment)
class UserInvestmentAdmin(admin.ModelAdmin):
    list_display = ['user', 'plan', 'amount', 'status', 'start_date', 'end_date']
    list_filter = ['status', 'plan', 'created_at']
    search_fields = ['user__email', 'plan__name']
    ordering = ['-created_at']
    list_select_related = ['user', 'plan']
    list_per_page = 50
    
    def get_readonly_fields(self, request, obj=None):
        """Make fields readonly only when editing existing investment."""
        if obj:  # Editing existing investment
            return ['user', 'plan', 'amount', 'start_date', 'expected_return', 'created_at', 'updated_at']
        return []  # Adding new investment - allow editing all fields
    
    def get_fieldsets(self, request, obj=None):
        """Return different fieldsets for add vs change forms."""
        if obj:  # Editing existing investment
            return (
                ('Investment Info', {
                    'fields': ('user', 'plan', 'amount')
                }),
                ('Dates', {
                    'fields': ('start_date', 'end_date')
                }),
                ('Returns', {
                    'fields': ('expected_return', 'earned')
                }),
                ('Status', {
                    'fields': ('status',)
                }),
                ('System', {
                    'fields': ('created_at', 'updated_at'),
                    'classes': ('collapse',)
                }),
            )
        else:  # Adding new investment
            return (
                ('Investment Info', {
                    'fields': ('user', 'plan', 'amount')
                }),
                ('Dates', {
                    'fields': ('end_date',)
                }),
                ('Returns', {
                    'fields': ('earned',)
                }),
                ('Status', {
                    'fields': ('status',)
                }),
            )
