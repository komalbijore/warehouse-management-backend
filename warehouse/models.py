from django.db import models

# Create your models here.

class WarehouseLocation(models.Model):

    LOCATION_TYPES = [
        ("TRANSFER", "Transfer Point"),
        ("STORAGE", "Storage"),
    ]

    location_code = models.CharField(
        max_length=5,
        unique=True
    )

    location_type = models.CharField(
        max_length=10,
        choices=LOCATION_TYPES
    )

    is_occupied = models.BooleanField(default=False)

    def __str__(self):
        return self.location_code



class Pallet(models.Model):

    pallet_number = models.CharField(
        max_length=20,
        unique=True
    )

    barcode = models.CharField(
        max_length=100,
        unique=True
    )

    product_name = models.CharField(max_length=100)

    quantity = models.PositiveIntegerField()

    destination_location = models.OneToOneField(
        WarehouseLocation,
        on_delete=models.PROTECT,
        related_name="pallet"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.pallet_number


class Shuttle(models.Model):

    identifier = models.CharField(
        max_length=20,
        unique=True
    )

    status = models.CharField(
        max_length=20,
        default="IDLE"
    )

    battery_percentage = models.PositiveSmallIntegerField(
        default=100
    )

    def __str__(self):
        return self.identifier


class OccupancyHistory(models.Model):
    date = models.DateField(unique=True)
    occupied_count = models.PositiveIntegerField()
    free_count = models.PositiveIntegerField()

    def __str__(self):
        return str(self.date)