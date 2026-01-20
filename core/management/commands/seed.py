from django.core.management.base import BaseCommand
from core.models import Category

class Command(BaseCommand):
    def handle(self, *args, **kwargs):
        categories = ['Cat 1', 'Cat 2', 'Cat 3']
        for cat in categories:
            Category.objects.get_or_create(name=cat)
        self.stdout.write("Categories created")
