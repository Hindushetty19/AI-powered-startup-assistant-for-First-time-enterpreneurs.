import json
import re

from django.core.management.base import BaseCommand

from ideas.models import BusinessIdea

FIXTURE_PATH = 'ideas/fixtures/ideas_seed.json'


def slugify_id(raw_id):
    return re.sub(r'[^a-z0-9_]+', '_', raw_id.lower())[:60]


class Command(BaseCommand):
    help = (
        'Loads the 18 starter business ideas (extracted from the original '
        'index.html IDEAS array) into the BusinessIdea table.'
    )

    def add_arguments(self, parser):
        parser.add_argument(
            '--reset', action='store_true',
            help='Delete existing non-custom ideas before seeding.',
        )

    def handle(self, *args, **options):
        with open(FIXTURE_PATH, encoding='utf-8') as f:
            raw_ideas = json.load(f)

        if options['reset']:
            deleted, _ = BusinessIdea.objects.filter(is_custom=False).delete()
            self.stdout.write(self.style.WARNING(f'Deleted {deleted} existing seed ideas.'))

        created, updated = 0, 0
        for item in raw_ideas:
            defaults = {
                'name': item['name'],
                'category': item['category'],
                'icon': item.get('icon', ''),
                'tags': item.get('tags', []),
                'min_budget': item['min'],
                'max_budget': item['max'],
                'demand': item['demand'],
                'competition': item['competition'],
                'unit_selling_price': item['unitSellingPrice'],
                'unit_cost': item['unitCost'],
                'default_monthly_fixed': item['defaultMonthlyFixed'],
                'default_daily_units': item['defaultDailyUnits'],
                'description': item['description'],
                'target_customers': item['targetCustomers'],
                'products': item['products'],
                'marketing': item.get('marketing', []),
                'resources': item.get('resources', []),
                'budget_split': item.get('budgetSplit', {}),
                'risks': item.get('risks', []),
                'swot': item.get('swot', {}),
                'is_custom': False,
            }
            obj, was_created = BusinessIdea.objects.update_or_create(
                slug=slugify_id(item['id']), defaults=defaults,
            )
            created += int(was_created)
            updated += int(not was_created)

        self.stdout.write(self.style.SUCCESS(
            f'Seed complete: {created} created, {updated} updated (of {len(raw_ideas)} total).'
        ))
