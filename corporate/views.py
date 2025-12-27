from rest_framework import viewsets
from corporate.models.core import Factory, ParentCompany, Product, Warehouse
from corporate.models.inventory import Inventory, StockMovement
from corporate.models.partners import Partner
from corporate.models.procurement import PurchaseOrder, PurchaseOrderItem, PurchaseReceipt
from corporate.models.sales import SalesDispatch, SalesOrder, SalesOrderItem
from rest_framework import permissions
from .serializers import (
    ParentCompanySerializer, FactorySerializer, PurchaseOrderItemSerializer, SalesOrderItemSerializer, WarehouseSerializer, ProductSerializer,
    InventorySerializer, StockMovementSerializer, PartnerSerializer,
    PurchaseOrderSerializer, PurchaseReceiptSerializer, PurchaseReceiptItemSerializer,
    SalesOrderSerializer, SalesDispatchSerializer, SalesDispatchItemSerializer
)

# ----------------------------
# CORE
# ----------------------------

class ParentCompanyViewSet(viewsets.ModelViewSet):
    queryset = ParentCompany.objects.all()
    serializer_class = ParentCompanySerializer

# class PurchaseOrderViewSet(viewsets.ModelViewSet):
#     queryset = PurchaseOrder.objects.all().prefetch_related('items')
#     serializer_class = PurchaseOrderSerializer
#     permission_classes = [permissions.IsAuthenticated]

from rest_framework.response import Response
from rest_framework import status

from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework import viewsets, status
from rest_framework.response import Response
from django.core.exceptions import ValidationError

from rest_framework import viewsets, status
from rest_framework.response import Response
from django.core.exceptions import ValidationError

from rest_framework import viewsets, status
from rest_framework.response import Response
from django.core.exceptions import ValidationError as DjangoValidationError

from rest_framework import viewsets, status
from rest_framework.response import Response
from django.core.exceptions import ValidationError as DjangoValidationError

class PurchaseOrderViewSet(viewsets.ModelViewSet):
    queryset = PurchaseOrder.objects.all()
    serializer_class = PurchaseOrderSerializer

    def handle_exception(self, exc):
        """
        Catches the strict model validation and turns it into 
        a friendly JSON response instead of a crash.
        """
        if isinstance(exc, (DjangoValidationError, PermissionError)):
            # Extract the friendly message we wrote in the model
            message = str(exc.message if hasattr(exc, 'message') else exc)
            if hasattr(exc, 'message_dict'):
                message = exc.message_dict.get('__all__', [message])[0]

            return Response({
                "status": "info",
                "message": message,
                "help": "Please add items to your procurement list to automatically generate a Purchase Order."
            }, status=status.HTTP_400_BAD_REQUEST)

        return super().handle_exception(exc)
# -------------------------------
# Purchase Order Item ViewSet
# -------------------------------
class PurchaseOrderItemViewSet(viewsets.ModelViewSet):
    queryset = PurchaseOrderItem.objects.all()
    serializer_class = PurchaseOrderItemSerializer
    permission_classes = [permissions.IsAuthenticated]

    # Optional: filter by supplier or PO
    def get_queryset(self):
        qs = super().get_queryset()
        supplier_id = self.request.query_params.get('supplier_id')
        po_id = self.request.query_params.get('purchase_order_id')
        if supplier_id:
            qs = qs.filter(purchase_order__supplier_id=supplier_id)
        if po_id:
            qs = qs.filter(purchase_order_id=po_id)
        return qs


class FactoryViewSet(viewsets.ModelViewSet):
    queryset = Factory.objects.all()
    serializer_class = FactorySerializer


class WarehouseViewSet(viewsets.ModelViewSet):
    queryset = Warehouse.objects.all()
    serializer_class = WarehouseSerializer


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer


class InventoryViewSet(viewsets.ModelViewSet):
    queryset = Inventory.objects.all()
    serializer_class = InventorySerializer


class StockMovementViewSet(viewsets.ModelViewSet):
    queryset = StockMovement.objects.all()
    serializer_class = StockMovementSerializer


# ----------------------------
# PARTNERS
# ----------------------------

class PartnerViewSet(viewsets.ModelViewSet):
    queryset = Partner.objects.all()
    serializer_class = PartnerSerializer


# ----------------------------
# PROCUREMENT
# ----------------------------

class PurchaseOrderViewSet(viewsets.ModelViewSet):
    queryset = PurchaseOrder.objects.all()
    serializer_class = PurchaseOrderSerializer


class PurchaseReceiptViewSet(viewsets.ModelViewSet):
    queryset = PurchaseReceipt.objects.all()
    serializer_class = PurchaseReceiptSerializer


# ----------------------------
# SALES
# ----------------------------

class SalesOrderViewSet(viewsets.ModelViewSet):
    queryset = SalesOrder.objects.all()
    serializer_class = SalesOrderSerializer

    def handle_exception(self, exc):
        """Catches the 'Direct Creation Blocked' error and sends a friendly message."""
        if isinstance(exc, (DjangoValidationError, PermissionError)):
            return Response({
                "status": "denied",
                "message": str(exc.message if hasattr(exc, 'message') else exc),
                "instruction": "POST to /api/sales-order-items/ to create or update an order."
            }, status=status.HTTP_400_BAD_REQUEST)
        return super().handle_exception(exc)

class SalesOrderItemViewSet(viewsets.ModelViewSet):
    queryset = SalesOrderItem.objects.all()
    serializer_class = SalesOrderItemSerializer

    def create(self, request, *args, **kwargs):
        """Intercepts the creation to handle the Model's Stock validation errors."""
        try:
            return super().create(request, *args, **kwargs)
        except DjangoValidationError as e:
            # This catches "Insufficient Stock" messages from the model
            return Response({
                "status": "inventory_error",
                "message": e.message if hasattr(e, 'message') else str(e)
            }, status=status.HTTP_400_BAD_REQUEST)


class SalesDispatchViewSet(viewsets.ModelViewSet):
    queryset = SalesDispatch.objects.all()
    serializer_class = SalesDispatchSerializer
