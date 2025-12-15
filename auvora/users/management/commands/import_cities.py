# users/management/commands/populate_cities.py
import requests
from django.core.management.base import BaseCommand
from main.models import Cities

URL = 'https://raw.githubusercontent.com/arbaev/russia-cities/refs/heads/master/russia-cities.json'

class Command(BaseCommand):
    def handle(self, *args, **options):
        Cities.objects.all().delete()                    # чистим всё старое (включая пустые slug)
        
        data = requests.get(
            "https://raw.githubusercontent.com/arbaev/russia-cities/refs/heads/master/russia-cities.json"
        ).json()

        # Создаём по одному — чтобы сработал твой save() и сгенерил slug
        for item in data:
            name = item["name"].strip()
            if not name:
                continue
            # если город уже есть — просто скипаем (не падаем)
            Cities.objects.get_or_create(name=name, defaults={'is_active': True})