from django.db import models
from django.conf import settings
from .base import TrackingModel, unique_file_path

def partner_image_upload(instance, filename):
    return unique_file_path(instance, filename, folder="partners")
class Partner(TrackingModel):
    TRACKING_PREFIX = "PAR"

    PARTNER_TYPES = (
        ("SUPPLIER", "Supplier"),
        ("CUSTOMER", "Customer"),
        ("BOTH", "Both"),
    )

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    partner_type = models.CharField(max_length=10, choices=PARTNER_TYPES)
    company_name = models.CharField(max_length=150, blank=True)
    image = models.ImageField(
        upload_to=partner_image_upload,
        blank=True, null=True
    )

    def save(self, *args, **kwargs):
        if not self.tracking_id:
            prefix = {
                "SUPPLIER": "SUP",
                "CUSTOMER": "CUS",
                "BOTH": "PAR",
            }.get(self.partner_type, "PAR")
            self.tracking_id = prefix
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.tracking_id} | {self.company_name or self.user.get_full_name()}"
