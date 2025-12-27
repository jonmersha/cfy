from django.db import models
from django.forms import ValidationError
from .base import BaseModel, TrackingModel, generate_tracking_id
from .partners import Partner
from .core import Product, Warehouse
from django.db import transaction
from django.db.models import F
from decimal import Decimal

class ProcurementItem(TrackingModel):
    supplier = models.ForeignKey(
        Partner,
        on_delete=models.PROTECT,
        limit_choices_to={"partner_type__in": ["SUPPLIER", "BOTH"]}
    )
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.DecimalField(max_digits=14, decimal_places=2)
    # Optional status (Pending, Processed)
    status = models.CharField(
        max_length=20, choices=[("PENDING", "Pending"), ("PROCESSED", "Processed")],
        default="PENDING"
    )

    def __str__(self):
        return f"{self.product.name} ({self.supplier}) x {self.quantity}"
# ================ Purchase Order Models ==================
class PurchaseOrderManager(models.Manager):
    def create(self, **kwargs):
        # Only allow creation if explicitly marked as internal
        if not kwargs.pop('_internal', False):
            raise PermissionError("Direct creation of Purchase Orders is disabled. Use PurchaseOrderItem.add_or_update_item()")
        return super().create(**kwargs)

class PurchaseOrder(BaseModel):
    STATUS_CHOICES = [
        ('PENDING', 'Pending'), 
        ('ORDERED', 'Ordered'), 
        ('RECEIVED', 'Received')
    ]
    
    id = models.BigAutoField(primary_key=True)
    tracking_id = models.CharField(max_length=20, unique=True, editable=False)
    supplier = models.ForeignKey(
        Partner, 
        on_delete=models.PROTECT, 
        limit_choices_to={"partner_type__in": ["SUPPLIER", "BOTH"]}
    )
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING')

    def clean(self):
        # If this is a new object, it has no items, so it shouldn't exist yet
        if self.pk is None and not getattr(self, '_internal_creation', False):
            raise ValidationError("Orders must be initialized through the procurement item process.")

    def save(self, *args, **kwargs):
        self.full_clean() # Forces the check above to run every time
        super().save(*args, **kwargs)

    @property
    def ordered_at(self):
        return self.created_at

class PurchaseOrderItem(BaseModel):
    purchase_order = models.ForeignKey(
        PurchaseOrder, 
        on_delete=models.CASCADE, 
        related_name="items"
    )
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.DecimalField(max_digits=12, decimal_places=2)
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        unique_together = ('purchase_order', 'product')

    @classmethod
    def add_or_update_item(cls, supplier, product, quantity, unit_price):
        """
        Main Business Logic: 
        Aggregates items into an existing 'PENDING' PO or creates a new one.
        """
        # Ensure quantity is a Decimal to avoid type mismatch
        qty_decimal = Decimal(str(quantity))
        
        with transaction.atomic():
            # 1. Get or Create the container PO for the supplier
            po, created = PurchaseOrder.objects.get_or_create(
                supplier=supplier,
                status='PENDING'
            )

            # 2. Get the row for this specific product, or create it
            item, item_created = cls.objects.get_or_create(
                purchase_order=po,
                product=product,
                defaults={
                    'quantity': qty_decimal, 
                    'unit_price': unit_price
                }
            )

            # 3. If the item already existed, update quantity and price
            if not item_created:
                item.quantity = F('quantity') + qty_decimal
                item.unit_price = unit_price 
                item.save()
                
                # CRITICAL: This line fixes the Serializer/Decimal error.
                # It reloads the object from the DB, replacing the 'F()' expression 
                # with the actual resulting number.
                item.refresh_from_db()
            
            return item        
# ================= Purchase Receipt Models ==================

class PurchaseReceipt(TrackingModel):
    TRACKING_PREFIX = "PRC"

    purchase_order = models.ForeignKey(
        PurchaseOrder, on_delete=models.PROTECT, related_name="receipts"
    )
    warehouse = models.ForeignKey(Warehouse, on_delete=models.PROTECT)
    received_at = models.DateTimeField(auto_now_add=True)


class PurchaseReceiptItem(models.Model):
    receipt = models.ForeignKey(
        PurchaseReceipt, on_delete=models.CASCADE, related_name="items"
    )
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.DecimalField(max_digits=14, decimal_places=2)
