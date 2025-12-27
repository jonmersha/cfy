from django.db import models
from .base import BaseModel
from .core import Product, Warehouse


class Inventory(BaseModel):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE)
    quantity = models.DecimalField(max_digits=14, decimal_places=2, default=0)

    class Meta:
        unique_together = ("product", "warehouse")

    def __str__(self):
        return f"{self.product} @ {self.warehouse} = {self.quantity}"


class StockMovement(BaseModel):
    class MovementType(models.TextChoices):
        SUPPLIER_TO_WAREHOUSE = "IN_SUP", "Supplier → Warehouse"
        WAREHOUSE_TO_CUSTOMER = "OUT_CUS", "Warehouse → Customer"
        WAREHOUSE_TRANSFER = "TRANSFER", "Warehouse Transfer"
        ADJUSTMENT = "ADJ", "Adjustment"

    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    movement_type = models.CharField(max_length=20, choices=MovementType.choices)
    quantity = models.DecimalField(max_digits=14, decimal_places=2)

    source_warehouse = models.ForeignKey(
        Warehouse, null=True, blank=True,
        on_delete=models.PROTECT,
        related_name="outgoing_movements"
    )
    destination_warehouse = models.ForeignKey(
        Warehouse, null=True, blank=True,
        on_delete=models.PROTECT,
        related_name="incoming_movements"
    )

    reference = models.CharField(max_length=30, blank=True)

    def __str__(self):
        return f"{self.movement_type} | {self.product} | {self.quantity}"
