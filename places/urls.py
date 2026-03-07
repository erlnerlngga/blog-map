from django.urls import path

from places.views import landing_view, map_view, search_places

app_name = "places"

urlpatterns = [
    path("", landing_view, name="landing"),
    path("map/", map_view, name="map"),
    path("api/places/search/", search_places, name="search"),
]
