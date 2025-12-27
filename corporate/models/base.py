import uuid
from django.db import models
from django.conf import settings
from django.utils import timezone
import os



def generate_tracking_id(prefix):
    partition = timezone.now().strftime("%Y%m%d")
    unique_part = uuid.uuid4().hex[:6].upper()
    return f"{prefix}{partition}{unique_part}"


def unique_file_path(instance, filename, folder="uploads"):
    """
    Generate a unique file path for uploaded files.
    Example: products/uuid4.png
    """
    ext = filename.split('.')[-1]
    # Generate UUID
    unique_filename = f"{uuid.uuid4().hex}.{ext}"
    # Return full path with folder
    return os.path.join(folder, unique_filename)


class BaseModel(models.Model):
    is_authorized = models.BooleanField(default=False)
    authorization_time = models.DateTimeField(null=True, blank=True, editable=False)
    authorized_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name="authorized_%(class)s_set",
        editable=False
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        if self.is_authorized and not self.authorization_time:
            self.authorization_time = timezone.now()
        super().save(*args, **kwargs)


class TrackingModel(BaseModel):
    id = models.BigAutoField(primary_key=True) 
    tracking_id = models.CharField(max_length=20, unique=True, editable=False)
    TRACKING_PREFIX = "GEN"

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        if not self.tracking_id:
            self.tracking_id = generate_tracking_id(self.TRACKING_PREFIX)
        super().save(*args, **kwargs)
