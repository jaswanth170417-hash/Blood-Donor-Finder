import json
from functools import lru_cache

from django.conf import settings


@lru_cache(maxsize=1)
def get_india_locations():
    location_file = settings.BASE_DIR / "static" / "data" / "india_locations.json"
    with location_file.open(encoding="utf-8") as source:
        return json.load(source)
