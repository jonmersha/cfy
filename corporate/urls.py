from rest_framework import routers
from django.urls import path, include
from .views import *

router = routers.DefaultRouter()
# Core Endpoints
router.register(r"parent-companies", ParentCompanyViewSet)
router.register(r"factories", FactoryViewSet)
router.register(r"warehouses", WarehouseViewSet)
router.register(r"products", ProductViewSet)
# Inventory Endpoints
router.register(r"inventories", InventoryViewSet)
router.register(r"stock-movements", StockMovementViewSet)
router.register(r"partners", PartnerViewSet)

# Procurement Endpoints

router.register(r'purchase-orders', PurchaseOrderViewSet, basename='purchase-order')
router.register(r'purchase-order-items', PurchaseOrderItemViewSet, basename='purchase-order-item')
router.register(r"purchase-orders", PurchaseOrderViewSet)
router.register(r"purchase-receipts", PurchaseReceiptViewSet)

# Sales Order Endpoints
router.register(r'sales-orders', SalesOrderViewSet, basename='sales-order')
router.register(r'sales-order-items', SalesOrderItemViewSet, basename='sales-order-item')
router.register(r"sales-dispatches", SalesDispatchViewSet)

urlpatterns = [
    path("", include(router.urls)),
]
