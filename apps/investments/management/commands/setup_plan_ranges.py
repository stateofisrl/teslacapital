"""
Management command to set up sequential investment plan ranges.
Usage: python manage.py setup_plan_ranges
"""

from django.core.management.base import BaseCommand
from apps.investments.models import InvestmentPlan


class Command(BaseCommand):
    help = 'Set up sequential ranges for investment plans based on their order'

    def handle(self, *args, **options):
        plans = InvestmentPlan.objects.filter(is_active=True).order_by('order', 'minimum_investment')
        
        if not plans.exists():
            self.stdout.write(self.style.WARNING('No active investment plans found.'))
            return
        
        self.stdout.write(self.style.SUCCESS(f'Found {plans.count()} active plans. Setting up sequential ranges...\n'))
        
        for i, plan in enumerate(plans):
            if i < plans.count() - 1:
                next_plan = plans[i + 1]
                # Set current plan's max to be next plan's min
                if plan.maximum_investment != next_plan.minimum_investment:
                    plan.maximum_investment = next_plan.minimum_investment
                    plan.save()
                    self.stdout.write(
                        self.style.SUCCESS(
                            f'✓ {plan.name}: ${plan.minimum_investment:,.2f} - ${plan.maximum_investment:,.2f}'
                        )
                    )
                else:
                    self.stdout.write(
                        f'  {plan.name}: Already correct (${plan.minimum_investment:,.2f} - ${plan.maximum_investment:,.2f})'
                    )
            else:
                # Last plan - set to unlimited or keep as is
                if plan.maximum_investment:
                    self.stdout.write(
                        f'  {plan.name}: ${plan.minimum_investment:,.2f} - ${plan.maximum_investment:,.2f} (Last plan)'
                    )
                else:
                    self.stdout.write(
                        self.style.SUCCESS(
                            f'✓ {plan.name}: ${plan.minimum_investment:,.2f} - Unlimited (Last plan)'
                        )
                    )
        
        self.stdout.write(self.style.SUCCESS('\nSequential ranges setup complete!'))
