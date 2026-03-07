from django.db import models


class Place(models.Model):
    class Category(models.TextChoices):
        FOOD = "food"
        ATTRACTION = "attraction"

    osm_id = models.CharField(max_length=100, unique=True)
    name = models.CharField(max_length=255)
    category = models.CharField(max_length=20, choices=Category.choices)
    category_name = models.CharField(max_length=100, blank=True)
    latitude = models.FloatField()
    longitude = models.FloatField()
    address = models.CharField(max_length=500, blank=True)
    image_url = models.URLField(max_length=500, blank=True)
    cuisine = models.CharField(max_length=200, blank=True)
    opening_hours = models.CharField(max_length=200, blank=True)
    fetched_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["category"]),
            models.Index(fields=["latitude", "longitude"]),
        ]

    def __str__(self):
        return f"{self.name} ({self.category})"


class SearchCache(models.Model):
    query = models.CharField(max_length=255)
    latitude = models.FloatField()
    longitude = models.FloatField()
    searched_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["query"]),
        ]

    def __str__(self):
        return f"{self.query} @ {self.searched_at}"
