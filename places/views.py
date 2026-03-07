from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render

from places.services import (
    GeocodingError,
    PlacesAPIError,
    search_and_cache,
)


def landing_view(request):
    return render(request, "places/landing.html")


@login_required
def map_view(request):
    return render(request, "places/map.html")


def search_places(request):
    query = request.GET.get("query", "").strip()
    if not query:
        return JsonResponse({"error": "query parameter is required"}, status=400)
    if len(query) > 200:
        return JsonResponse({"error": "query too long (max 200 chars)"}, status=400)

    try:
        lat, lng, places = search_and_cache(query)
    except GeocodingError as e:
        return JsonResponse({"error": str(e)}, status=404)
    except PlacesAPIError as e:
        return JsonResponse({"error": str(e)}, status=502)

    return JsonResponse({"lat": lat, "lng": lng, "places": places})
