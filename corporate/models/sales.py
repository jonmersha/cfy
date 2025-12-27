from django.db import models

from corporate.models.inventory import Inventory
from .base import BaseModel, TrackingModel
from .partners import Partner
from .core import Product, Warehouse


from django.db import models, transaction
from django.core.exceptions import ValidationError
from django.db.models import F
from decimal import Decimal

class SalesOrderManager(models.Manager):
    def create(self, **kwargs):
        if not kwargs.pop('_internal', False):
            raise PermissionError("Direct creation of Sales Orders is disabled. Use SalesOrderItem.add_or_update_item()")
        return super().create(**kwargs)

class SalesOrder(BaseModel):
    # customer = models.ForeignKey(Partner, on_delete=models.PROTECT, limit_choices_to={"partner_type__in": ["CUSTOMER", "BOTH"]})
    # warehouse = models.ForeignKey('Warehouse', on_delete=models.PROTECT)
    # status = models.CharField(max_length=20, default='DRAFT', choices=[('DRAFT', 'Draft'), ('CONFIRMED', 'Confirmed')])
    TRACKING_PREFIX = "SO"
    
    # If TrackingModel doesn't have it, you must add it here:
    tracking_id = models.CharField(max_length=20, unique=True, editable=False)
    
    customer = models.ForeignKey(Partner, on_delete=models.PROTECT)
    warehouse = models.ForeignKey('Warehouse', on_delete=models.PROTECT)
    objects = SalesOrderManager()

    def clean(self):
        if self.pk is None and not getattr(self, '_internal_creation', False):
            raise ValidationError("Sales Orders must be initialized through the sales item process.")

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

class SalesOrderItem(BaseModel):
    sales_order = models.ForeignKey(SalesOrder, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.DecimalField(max_digits=12, decimal_places=2)
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        unique_together = ('sales_order', 'product')

    @classmethod
    def add_or_update_item(cls, customer, warehouse, product, quantity, unit_price):
        """
        Logic updated to use 'Inventory' model and 'is_authorized' field.
        """
        qty_decimal = Decimal(str(quantity))
        
        with transaction.atomic():
            # 1. Check Inventory instead of Stock
            # .select_for_update() prevents race conditions during high-volume sales
            inventory = Inventory.objects.filter(
                warehouse=warehouse, 
                product=product
            ).select_for_update().first()
            
            if not inventory or inventory.quantity < qty_decimal:
                available = inventory.quantity if inventory else 0
                raise ValidationError(
                    f"Insufficient inventory in {warehouse.name}. "
                    f"Requested: {qty_decimal}, Available: {available}"
                )

            # 2. Reference SalesOrder using is_authorized=False (Draft mode)
            so = SalesOrder.objects.filter(
                customer=customer, 
                warehouse=warehouse, 
                is_authorized=False
            ).first()

            if not so:
                so = SalesOrder(
                    customer=customer, 
                    warehouse=warehouse, 
                    is_authorized=False
                )
                so._internal_creation = True
                so.save(_internal=True)

            # 3. Upsert SalesOrderItem
            item, created = cls.objects.get_or_create(
                sales_order=so,
                product=product,
                defaults={'quantity': qty_decimal, 'unit_price': unit_price}
            )

            if not created:
                item.quantity = F('quantity') + qty_decimal
                item.unit_price = unit_price
                item.save()
                item.refresh_from_db()
            
            return item
class SalesDispatch(TrackingModel):
    TRACKING_PREFIX = "DSP"

    sales_order = models.ForeignKey(
        SalesOrder, on_delete=models.PROTECT, related_name="dispatches"
    )
    warehouse = models.ForeignKey(Warehouse, on_delete=models.PROTECT)
    dispatched_at = models.DateTimeField(auto_now_add=True)


class SalesDispatchItem(models.Model):
    dispatch = models.ForeignKey(
        SalesDispatch, on_delete=models.CASCADE, related_name="items"
    )
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.DecimalField(max_digits=14, decimal_places=2)
