from django.contrib import admin

from places.models import Place, SearchCache


@admin.register(Place)
class PlaceAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "category_name", "address", "fetched_at")
    list_filter = ("category",)
    search_fields = ("name", "address")
    readonly_fields = ("osm_id", "fetched_at")


@admin.register(SearchCache)
class SearchCacheAdmin(admin.ModelAdmin):
    list_display = ("query", "latitude", "longitude", "searched_at")
    search_fields = ("query",)
    readonly_fields = ("searched_at",)
