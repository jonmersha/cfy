from django.db import models
from .base import TrackingModel, unique_file_path

def company_logo_upload(instance, filename):
    return unique_file_path(instance, filename, folder="company_logos")

def company_banner_upload(instance, filename):
    return unique_file_path(instance, filename, folder="company_banners")

def product_main_image_upload(instance, filename):
    return unique_file_path(instance, filename, folder="products")

def product_banner_upload(instance, filename):
    return unique_file_path(instance, filename, folder="products/banners")



class ParentCompany(TrackingModel):
    TRACKING_PREFIX = "PCO"
    name = models.CharField(max_length=150)
    country = models.CharField(max_length=100, blank=True)
    city = models.CharField(max_length=100, blank=True)
    comny_description = models.TextField(blank=True)
    logo = models.ImageField(
        upload_to=company_logo_upload,
        blank=True, null=True
    )
    banner = models.ImageField(
        upload_to=company_banner_upload,
        blank=True, null=True
    )
    def __str__(self):
        return f"{self.name}"


class Factory(TrackingModel):
    type=[
        ("Manufacturing","Manufacturing"),
        ("Selling","Selling")]
    TRACKING_PREFIX = "FCT"
    name = models.CharField(max_length=100)
    site_address = models.CharField(max_length=255, blank=True)
    location_name = models.CharField(max_length=100, blank=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, blank=True, null=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, blank=True, null=True)
    type=models.CharField(max_length=100, choices=type, default="Manufacturing")
    parent_company = models.ForeignKey(
        ParentCompany,
        on_delete=models.CASCADE,
        related_name="factories"
    )

    def __str__(self):
        return f"{self.name} ({self.parent_company.name})"


class Warehouse(TrackingModel):
    TRACKING_PREFIX = "WRH"
    name = models.CharField(max_length=100)
    factory = models.ForeignKey(Factory, on_delete=models.CASCADE)
    capacity = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.name} ({self.factory.name})"


# -------------------------------
# Product
# -------------------------------
class Product(TrackingModel):
    TYPES = (
        ("Raw", "Raw Material"),
        ("Semi", "Semi Finished"),
        ("Finished", "Finished Product"),
    )
    TRACKING_PREFIX = "PRD"
    name = models.CharField(max_length=100)
    main_image = models.ImageField(
        upload_to=product_main_image_upload,
        blank=True, null=True
    )
    
    produc_type=models.CharField(max_length=100, choices=TYPES, default="Raw")

    banner1 = models.ImageField(
        upload_to=product_banner_upload,
        blank=True, null=True
    )
    banner2 = models.ImageField(
        upload_to=product_banner_upload,
        blank=True, null=True
    )
    banner3 = models.ImageField(
        upload_to=product_banner_upload,
        blank=True, null=True
    )
    banner4 = models.ImageField(
        upload_to=product_banner_upload,
        blank=True, null=True
    )
    banner5 = models.ImageField(
        upload_to=product_banner_upload,
        blank=True, null=True
    )
    def __str__(self):
        return f"{self.name}"

