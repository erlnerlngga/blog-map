import logging
from datetime import timedelta

import requests
from django.utils import timezone

from places.models import Place, SearchCache

logger = logging.getLogger(__name__)

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
OVERPASS_URL = "https://overpass-api.de/api/interpreter"
HTTP_TIMEOUT = 15
CACHE_TTL_HOURS = 24

FOOD_AMENITIES = "restaurant|cafe|fast_food|bar|pub|food_court|ice_cream"
ATTRACTION_TOURISM = "museum|gallery|artwork|attraction|viewpoint|theme_park|zoo"
ATTRACTION_HISTORIC = "monument|memorial|castle|ruins|archaeological_site"


class GeocodingError(Exception):
    pass


class PlacesAPIError(Exception):
    pass


def geocode(query):
    """Convert a city/address string to (lat, lng) using Nominatim."""
    try:
        response = requests.get(
            NOMINATIM_URL,
            params={"q": query, "format": "json", "limit": 1},
            headers={"User-Agent": "blog-map/1.0"},
            timeout=HTTP_TIMEOUT,
        )
        response.raise_for_status()
    except requests.RequestException as e:
        logger.error("Nominatim request failed: %s", e)
        raise GeocodingError("Could not connect to geocoding service") from e

    results = response.json()
    if not results:
        raise GeocodingError(f"Could not find location: {query}")

    return float(results[0]["lat"]), float(results[0]["lon"])


def _build_overpass_query(lat, lng, radius=2000):
    """Build an Overpass QL query for food and attraction places."""
    return (
        f'[out:json][timeout:10];'
        f'('
        f'node["amenity"~"^({FOOD_AMENITIES})$"](around:{radius},{lat},{lng});'
        f'node["tourism"~"^({ATTRACTION_TOURISM})$"](around:{radius},{lat},{lng});'
        f'node["historic"~"^({ATTRACTION_HISTORIC})$"](around:{radius},{lat},{lng});'
        f');'
        f'out body 50;'
    )


def _classify_osm_element(tags):
    """Classify an OSM element as food or attraction."""
    amenity = tags.get("amenity", "")
    if amenity in FOOD_AMENITIES.split("|"):
        return Place.Category.FOOD, amenity.replace("_", " ").title()

    tourism = tags.get("tourism", "")
    if tourism in ATTRACTION_TOURISM.split("|"):
        return Place.Category.ATTRACTION, tourism.replace("_", " ").title()

    historic = tags.get("historic", "")
    if historic in ATTRACTION_HISTORIC.split("|"):
        return Place.Category.ATTRACTION, historic.replace("_", " ").title()

    return Place.Category.ATTRACTION, "Place of Interest"


def fetch_nearby_places(lat, lng, radius=2000):
    """Fetch nearby food and attraction places from OpenStreetMap via Overpass API."""
    query = _build_overpass_query(lat, lng, radius)

    try:
        response = requests.post(
            OVERPASS_URL,
            data={"data": query},
            timeout=HTTP_TIMEOUT,
        )
        response.raise_for_status()
    except requests.RequestException as e:
        logger.error("Overpass request failed: %s", e)
        raise PlacesAPIError("Could not fetch places from OpenStreetMap") from e

    data = response.json()
    all_places = []

    for element in data.get("elements", []):
        tags = element.get("tags", {})
        name = tags.get("name")
        if not name:
            continue

        osm_id = f"node/{element['id']}"
        category, category_name = _classify_osm_element(tags)

        addr_parts = [
            tags.get("addr:street", ""),
            tags.get("addr:housenumber", ""),
            tags.get("addr:city", ""),
        ]
        address = ", ".join(p for p in addr_parts if p)

        all_places.append({
            "osm_id": osm_id,
            "name": name,
            "category": category,
            "category_name": category_name,
            "latitude": element["lat"],
            "longitude": element["lon"],
            "address": address,
            "image_url": tags.get("image", ""),
            "cuisine": tags.get("cuisine", "").replace(";", ", "),
            "opening_hours": tags.get("opening_hours", ""),
        })

    return all_places


def _save_places_to_db(places_data):
    """Upsert places into the database."""
    for p in places_data:
        Place.objects.update_or_create(
            osm_id=p["osm_id"],
            defaults={
                "name": p["name"],
                "category": p["category"],
                "category_name": p["category_name"],
                "latitude": p["latitude"],
                "longitude": p["longitude"],
                "address": p["address"],
                "image_url": p["image_url"],
                "cuisine": p["cuisine"],
                "opening_hours": p["opening_hours"],
            },
        )


def search_and_cache(query):
    """
    Search for places near a location.
    Returns (lat, lng, places_list).
    Uses cached results if the same query was searched within CACHE_TTL_HOURS.
    """
    normalized_query = query.strip().lower()

    cutoff = timezone.now() - timedelta(hours=CACHE_TTL_HOURS)
    cached = SearchCache.objects.filter(
        query=normalized_query, searched_at__gte=cutoff
    ).first()

    if cached:
        lat, lng = cached.latitude, cached.longitude
        places = Place.objects.filter(
            latitude__range=(lat - 0.05, lat + 0.05),
            longitude__range=(lng - 0.05, lng + 0.05),
        )
        return lat, lng, list(places.values(
            "id", "name", "category", "category_name",
            "latitude", "longitude", "address",
            "image_url", "cuisine", "opening_hours",
        ))

    lat, lng = geocode(normalized_query)

    try:
        places_data = fetch_nearby_places(lat, lng)
        _save_places_to_db(places_data)
    except PlacesAPIError:
        stale_cached = SearchCache.objects.filter(query=normalized_query).first()
        if stale_cached:
            lat, lng = stale_cached.latitude, stale_cached.longitude
            places = Place.objects.filter(
                latitude__range=(lat - 0.05, lat + 0.05),
                longitude__range=(lng - 0.05, lng + 0.05),
            )
            return lat, lng, list(places.values(
                "id", "name", "category", "category_name",
                "latitude", "longitude", "address",
                "image_url", "cuisine", "opening_hours",
            ))
        raise

    SearchCache.objects.update_or_create(
        query=normalized_query,
        defaults={"latitude": lat, "longitude": lng},
    )

    places = Place.objects.filter(
        latitude__range=(lat - 0.05, lat + 0.05),
        longitude__range=(lng - 0.05, lng + 0.05),
    )
    return lat, lng, list(places.values(
        "id", "name", "category", "category_name",
        "latitude", "longitude", "address",
        "image_url", "cuisine", "opening_hours",
    ))
