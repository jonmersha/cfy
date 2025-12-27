from rest_framework import serializers

from corporate.models.core import Factory, ParentCompany,  Product, Warehouse
from corporate.models.inventory import Inventory, StockMovement
from corporate.models.partners import Partner
from corporate.models.procurement import PurchaseOrder, PurchaseOrderItem, PurchaseReceipt, PurchaseReceiptItem
from corporate.models.sales import SalesDispatch, SalesDispatchItem, SalesOrder, SalesOrderItem
from rest_framework import serializers
from rest_framework import serializers




# =========================
# CORE MODELS
# =========================

# -------------------------------
# ParentCompany Serializer
# -------------------------------
class ParentCompanySerializer(serializers.ModelSerializer):
    class Meta:
        model = ParentCompany
        fields = [
            "id",
            "tracking_id",
            "name",
            "country",
            "city",
            "comny_description",
            "logo",
            "banner",
            "created_at",
            "updated_at",
        ]


# -------------------------------
# Factory Serializer
# -------------------------------
class FactorySerializer(serializers.ModelSerializer):
    # Nested read-only representation of ParentCompany
    parent_company = ParentCompanySerializer(read_only=True)
    # Write-only field for creating/updating
    parent_company_id = serializers.PrimaryKeyRelatedField(
        queryset=ParentCompany.objects.all(),
        source="parent_company",
        write_only=True
    )

    class Meta:
        model = Factory
        fields = [
            "id",
            "tracking_id",
            "name",
            "location_name",
            "latitude",
            "longitude",
            "type",
            "site_address",
            "parent_company",
            "parent_company_id",
            "created_at",
            "updated_at",
        ]


# -------------------------------
# Warehouse Serializer
# -------------------------------
class WarehouseSerializer(serializers.ModelSerializer):
    # Nested read-only representation of Factory
    factory = FactorySerializer(read_only=True)
    # Write-only field for creating/updating
    factory_id = serializers.PrimaryKeyRelatedField(
        queryset=Factory.objects.all(),
        source="factory",
        write_only=True
    )

    class Meta:
        model = Warehouse
        fields = [
            "id",
            "tracking_id",
            "name",
            "capacity",
            "factory",
            "factory_id",
            "created_at",
            "updated_at",
        ]


# -------------------------------
# Product Serializer
# -------------------------------
class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = [
            "id",
            "tracking_id",
            "name",
            "produc_type",
            "main_image",
            "banner1",
            "banner2",
            "banner3",
            "banner4",
            "banner5",
            "created_at",
            "updated_at",
        ]


class InventorySerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    product_id = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.all(),
        source='product',
        write_only=True
    )

    warehouse = WarehouseSerializer(read_only=True)
    warehouse_id = serializers.PrimaryKeyRelatedField(
        queryset=Warehouse.objects.all(),
        source='warehouse',
        write_only=True
    )

    class Meta:
        model = Inventory
        fields = "__all__"


class StockMovementSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    product_id = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.all(),
        source='product',
        write_only=True
    )

    source_warehouse = WarehouseSerializer(read_only=True)
    source_warehouse_id = serializers.PrimaryKeyRelatedField(
        queryset=Warehouse.objects.all(),
        source='source_warehouse',
        write_only=True,
        required=False,
        allow_null=True
    )

    destination_warehouse = WarehouseSerializer(read_only=True)
    destination_warehouse_id = serializers.PrimaryKeyRelatedField(
        queryset=Warehouse.objects.all(),
        source='destination_warehouse',
        write_only=True,
        required=False,
        allow_null=True
    )

    class Meta:
        model = StockMovement
        fields = "__all__"

# =========================
# PARTNERS
# =========================

class PartnerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Partner
        fields = "__all__"

# =========================
# PROCUREMENT
# =========================

class PurchaseReceiptItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    product_id = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.all(),
        source='product',
        write_only=True
    )

    class Meta:
        model = PurchaseReceiptItem
        fields = "__all__"


# -------------------------------
# Purchase Order Serializer
# -------------------------------
# Purchase Order Item Serializer
# -------------------------------
class PurchaseOrderItemSerializer(serializers.ModelSerializer):
    product_id = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.all(),
        source='product',
        write_only=True
    )
    supplier_id = serializers.PrimaryKeyRelatedField(
        queryset=Partner.objects.filter(partner_type__in=['SUPPLIER', 'BOTH']),
        source='purchase_order.supplier',
        write_only=True
    )

    class Meta:
        model = PurchaseOrderItem
        fields = ['id', 'purchase_order', 'supplier_id', 'product_id', 'quantity', 'unit_price']
        read_only_fields = ['purchase_order']

    def create(self, validated_data):
        supplier = validated_data['purchase_order']['supplier']
        product = validated_data['product']
        quantity = validated_data['quantity']
        unit_price = validated_data['unit_price']

        # Use class method to add or update
        item = PurchaseOrderItem.add_or_update_item(supplier, product, quantity, unit_price)
        return item


# -------------------------------
# Purchase Order Serializer
# -------------------------------
class PurchaseOrderSerializer(serializers.ModelSerializer):
    items = PurchaseOrderItemSerializer(many=True, read_only=True)
    supplier_id = serializers.PrimaryKeyRelatedField(
        queryset=Partner.objects.filter(partner_type__in=['SUPPLIER', 'BOTH']),
        source='supplier',
        write_only=True
    )
    supplier = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = PurchaseOrder
        fields = ['id', 'tracking_id', 'supplier', 'supplier_id', 'status', 'items', 'created_at', 'updated_at']
        read_only_fields = ['tracking_id', 'items', 'created_at', 'updated_at']
# -------------------------------


class PurchaseReceiptSerializer(serializers.ModelSerializer):
    purchase_order = PurchaseOrderSerializer(read_only=True)
    purchase_order_id = serializers.PrimaryKeyRelatedField(
        queryset=PurchaseOrder.objects.all(),
        source='purchase_order',
        write_only=True
    )

    warehouse = WarehouseSerializer(read_only=True)
    warehouse_id = serializers.PrimaryKeyRelatedField(
        queryset=Warehouse.objects.all(),
        source='warehouse',
        write_only=True
    )

    items = PurchaseReceiptItemSerializer(many=True)

    class Meta:
        model = PurchaseReceipt
        fields = "__all__"

# =========================
# SALES
# =========================

class SalesDispatchItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    product_id = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.all(),
        source='product',
        write_only=True
    )

    class Meta:
        model = SalesDispatchItem
        fields = "__all__"


# class SalesOrderSerializer(serializers.ModelSerializer):
#     customer = PartnerSerializer(read_only=True)
#     customer_id = serializers.PrimaryKeyRelatedField(
#         queryset=Partner.objects.all(),
#         source='customer',
#         write_only=True
#     )

#     class Meta:
#         model = SalesOrder
#         fields = "__all__"



class SalesOrderItemSerializer(serializers.ModelSerializer):
    # These fields help the serializer identify the context for the logic
    customer = serializers.PrimaryKeyRelatedField(queryset=Partner.objects.all(), write_only=True)
    warehouse = serializers.PrimaryKeyRelatedField(queryset=Warehouse.objects.all(), write_only=True)

    class Meta:
        model = SalesOrderItem
        fields = ['id', 'sales_order', 'product', 'quantity', 'unit_price', 'customer', 'warehouse']
        read_only_fields = ['sales_order']

    def create(self, validated_data):
        # We extract the context and call our Model's business logic
        return SalesOrderItem.add_or_update_item(
            customer=validated_data['customer'],
            warehouse=validated_data['warehouse'],
            product=validated_data['product'],
            quantity=validated_data['quantity'],
            unit_price=validated_data['unit_price']
        )

class SalesOrderSerializer(serializers.ModelSerializer):
    items = SalesOrderItemSerializer(many=True, read_only=True)
    customer_name = serializers.CharField(source='customer.name', read_only=True)
    warehouse_name = serializers.CharField(source='warehouse.name', read_only=True)

    class Meta:
        model = SalesOrder
        fields = ['id', 'tracking_id', 'customer', 'customer_name', 'warehouse', 'warehouse_name', 'status', 'items']
class SalesDispatchSerializer(serializers.ModelSerializer):
    sales_order = SalesOrderSerializer(read_only=True)
    sales_order_id = serializers.PrimaryKeyRelatedField(
        queryset=SalesOrder.objects.all(),
        source='sales_order',
        write_only=True
    )

    warehouse = WarehouseSerializer(read_only=True)
    warehouse_id = serializers.PrimaryKeyRelatedField(
        queryset=Warehouse.objects.all(),
        source='warehouse',
        write_only=True
    )

    items = SalesDispatchItemSerializer(many=True)

    class Meta:
        model = SalesDispatch
        fields = "__all__"
