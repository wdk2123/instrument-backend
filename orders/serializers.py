# orders/serializers.py

from rest_framework import serializers
from .models import Order, OrderItem
from products.serializers import ProductListSerializer


class OrderItemSerializer(serializers.ModelSerializer):
    product_detail = ProductListSerializer(source='product', read_only=True)

    class Meta:
        model = OrderItem
        fields = ['id', 'product', 'product_detail', 'quantity', 'price', 'total']
        read_only_fields = ['total']


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    status_display = serializers.CharField(
        source='get_status_display', read_only=True
    )

    class Meta:
        model = Order
        fields = [
            'id', 'order_number', 'user', 'guest_name', 'guest_phone',
            'guest_email', 'status', 'status_display', 'shipping_country',
            'shipping_address', 'shipping_city', 'preferred_contact',
            'contact_number', 'payment_method', 'is_paid',
            'is_teaching_order', 'is_group_discount', 'subtotal',
            'shipping_cost', 'discount_amount', 'total', 'notes',
            'items', 'created_at', 'updated_at'
        ]
        read_only_fields = ['order_number', 'total', 'user']


class CreateOrderSerializer(serializers.ModelSerializer):
    """Serializer for creating orders"""

    items = serializers.ListField(child=serializers.DictField(), write_only=True)

    class Meta:
        model = Order
        fields = [
            'shipping_country', 'shipping_address', 'shipping_city',
            'preferred_contact', 'contact_number', 'payment_method',
            'is_teaching_order', 'is_group_discount', 'notes', 'items',
            'guest_name', 'guest_phone', 'guest_email'
        ]

    def create(self, validated_data):
        items_data = validated_data.pop('items')
        user = self.context['request'].user

        if user.is_authenticated:
            validated_data['user'] = user

        order = Order.objects.create(**validated_data)

        subtotal = 0
        for item_data in items_data:
            from products.models import Product
            product = Product.objects.get(id=item_data['product_id'])
            quantity = item_data.get('quantity', 1)
            price = product.discounted_price

            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=quantity,
                price=price
            )
            subtotal += price * quantity

        # Calculate shipping
        shipping_cost = 0
        if order.shipping_country:
            shipping_cost = order.shipping_country.total_shipping_cost

        # Group discount
        discount = 0
        if order.is_group_discount:
            discount = subtotal * 10 / 100  # 10% group discount

        order.subtotal = subtotal
        order.shipping_cost = shipping_cost
        order.discount_amount = discount
        order.save()

        return order