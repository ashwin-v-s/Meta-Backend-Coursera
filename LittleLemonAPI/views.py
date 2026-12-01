"""
Views for the Little Lemon API.
"""

from datetime import date
from decimal import Decimal

from django.contrib.auth.models import User, Group
from django.db import transaction
from django.shortcuts import get_object_or_404

from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.pagination import PageNumberPagination

from .models import Category, MenuItem, Cart, Order, OrderItem
from .serializers import (
    CategorySerializer, MenuItemSerializer, CartSerializer,
    OrderSerializer, UserSerializer
)
from .permissions import IsManager, is_manager, is_delivery_crew


# ==================== User Group Management Views ====================

class GroupUsersView(APIView):
    """Base view for managing users in a group"""
    permission_classes = [IsAuthenticated, IsManager]
    group_name = None  # Set in subclasses

    def get(self, request):
        """List all users in the group"""
        users = User.objects.filter(groups__name=self.group_name)
        serializer = UserSerializer(users, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        """Add a user to the group"""
        username = request.data.get("username")
        if not username:
            return Response(
                {"username": ["This field is required."]},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        user = get_object_or_404(User, username=username)
        group = Group.objects.get(name=self.group_name)
        group.user_set.add(user)
        
        return Response(
            {"message": f"User added to the {self.group_name} group."},
            status=status.HTTP_201_CREATED
        )


class GroupUserDetailView(APIView):
    """Base view for removing a user from a group"""
    permission_classes = [IsAuthenticated, IsManager]
    group_name = None  # Set in subclasses

    def delete(self, request, pk):
        """Remove a user from the group"""
        user = get_object_or_404(User, pk=pk)
        group = Group.objects.get(name=self.group_name)
        group.user_set.remove(user)
        
        return Response(
            {"message": "User removed."},
            status=status.HTTP_200_OK
        )


class ManagerUsersView(GroupUsersView):
    """Manage users in the Manager group"""
    group_name = "Manager"


class ManagerUserDetailView(GroupUserDetailView):
    """Remove users from the Manager group"""
    group_name = "Manager"


class DeliveryCrewUsersView(GroupUsersView):
    """Manage users in the Delivery Crew group"""
    group_name = "Delivery Crew"


class DeliveryCrewUserDetailView(GroupUserDetailView):
    """Remove users from the Delivery Crew group"""
    group_name = "Delivery Crew"


# ==================== Category Views ====================

class CategoryPagination(PageNumberPagination):
    """Custom pagination for categories"""
    page_size = 10
    page_size_query_param = 'perpage'
    max_page_size = 50


class CategoryListView(generics.ListAPIView):
    """
    List all categories.
    GET: Any authenticated user
    """
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticated]
    pagination_class = CategoryPagination


# ==================== Menu Item Views ====================

class MenuPagination(PageNumberPagination):
    """Custom pagination for menu items"""
    page_size = 3
    page_size_query_param = 'perpage'
    max_page_size = 50


class MenuItemsView(generics.ListCreateAPIView):
    """
    List all menu items or create a new one.
    GET: Any authenticated user
    POST: Manager/Admin only
    """
    queryset = MenuItem.objects.select_related('category').all()
    serializer_class = MenuItemSerializer
    pagination_class = MenuPagination
    
    # Filtering, searching, and ordering
    filterset_fields = ['category__title', 'featured']
    search_fields = ['title', 'category__title']
    ordering_fields = ['price', 'title']

    def get_permissions(self):
        """Read for any authenticated user; write only for managers/admins"""
        if self.request.method == 'GET':
            return [IsAuthenticated()]
        return [IsAuthenticated(), IsManager()]


class SingleMenuItemView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update, or delete a menu item.
    GET: Any authenticated user
    PUT/PATCH/DELETE: Manager/Admin only
    """
    queryset = MenuItem.objects.select_related('category').all()
    serializer_class = MenuItemSerializer

    def get_permissions(self):
        """Read for any authenticated user; write only for managers/admins"""
        if self.request.method == 'GET':
            return [IsAuthenticated()]
        return [IsAuthenticated(), IsManager()]


# ==================== Cart Views ====================

class CartView(generics.ListCreateAPIView):
    """
    View and manage the authenticated user's cart.
    GET: List all items in my cart
    POST: Add an item to my cart
    DELETE: Clear my cart
    """
    serializer_class = CartSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = None  # No pagination for cart

    def get_queryset(self):
        """Return only the current user's cart items"""
        return Cart.objects.filter(user=self.request.user).select_related('menuitem')

    def perform_create(self, serializer):
        """Create a cart item for the current user"""
        menuitem = serializer.validated_data['menuitem']
        quantity = serializer.validated_data['quantity']
        
        # Check if item already in cart
        if Cart.objects.filter(user=self.request.user, menuitem=menuitem).exists():
            raise ValidationError({"detail": "This item is already in your cart."})
        
        # Calculate prices from the menu item
        unit_price = menuitem.price
        price = unit_price * quantity
        
        # Save with computed fields
        serializer.save(
            user=self.request.user,
            unit_price=unit_price,
            price=price
        )

    def delete(self, request, *args, **kwargs):
        """Clear the current user's cart"""
        Cart.objects.filter(user=request.user).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


# ==================== Order Views ====================

class OrderListView(generics.ListCreateAPIView):
    """
    List orders or create a new order.
    GET: 
        - Managers/Admins: all orders
        - Delivery Crew: assigned orders
        - Customers: own orders
    POST: Create order from cart (customers)
    """
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """Return orders based on user role"""
        user = self.request.user
        
        if is_manager(user):
            return Order.objects.all().prefetch_related('order_items')
        
        if is_delivery_crew(user):
            return Order.objects.filter(delivery_crew=user).prefetch_related('order_items')
        
        # Customer: own orders only
        return Order.objects.filter(user=user).prefetch_related('order_items')

    def create(self, request, *args, **kwargs):
        """Create an order from the user's cart"""
        user = request.user
        
        # Fetch cart items
        cart_items = Cart.objects.filter(user=user).select_related('menuitem')
        
        if not cart_items.exists():
            return Response(
                {"detail": "Your cart is empty. Add items before placing an order."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Create order and order items in a transaction
        with transaction.atomic():
            # Calculate total
            total = sum(item.price for item in cart_items)
            
            # Create order
            order = Order.objects.create(
                user=user,
                status=False,
                delivery_crew=None,
                total=total,
                date=date.today()
            )
            
            # Create order items
            OrderItem.objects.bulk_create([
                OrderItem(
                    order=order,
                    menuitem=item.menuitem,
                    quantity=item.quantity,
                    unit_price=item.unit_price,
                    price=item.price
                )
                for item in cart_items
            ])
            
            # Clear the cart
            cart_items.delete()
        
        # Return the created order
        serializer = self.get_serializer(order)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class OrderDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update, or delete an order.
    GET: 
        - Managers/Admins: any order
        - Delivery Crew: assigned orders only
        - Customers: own orders only
    PATCH/PUT:
        - Managers/Admins: can assign delivery crew and change status
        - Delivery Crew: can only change status (assigned orders)
        - Customers: forbidden
    DELETE:
        - Managers/Admins only
    """
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        """Get order with access control"""
        order = get_object_or_404(Order, pk=self.kwargs['pk'])
        user = self.request.user
        
        # Check if user has access to this order
        allowed = (
            is_manager(user)
            or order.user_id == user.id
            or (is_delivery_crew(user) and order.delivery_crew_id == user.id)
        )
        
        if not allowed:
            raise PermissionDenied("You do not have access to this order.")
        
        return order

    def update(self, request, *args, **kwargs):
        """Update order with role-based field restrictions"""
        user = request.user
        order = self.get_object()
        
        # Determine allowed fields based on role
        if is_manager(user):
            allowed_fields = {'delivery_crew', 'status'}
        elif is_delivery_crew(user):
            # Crew can only update status and only for assigned orders
            if order.delivery_crew_id != user.id:
                raise PermissionDenied("You can only modify orders assigned to you.")
            allowed_fields = {'status'}
        else:
            raise PermissionDenied("Customers cannot modify orders.")
        
        # Check for forbidden fields
        forbidden = set(request.data.keys()) - allowed_fields
        if forbidden:
            raise PermissionDenied(
                f"You are not allowed to modify: {sorted(forbidden)}."
            )
        
        # Validate status if provided
        if 'status' in request.data:
            status_value = request.data['status']
            if str(status_value) not in ('0', '1', 'False', 'True'):
                raise ValidationError({
                    "status": ["Status must be 0 (out for delivery) or 1 (delivered)."]
                })
        
        # Validate delivery_crew if provided
        if 'delivery_crew' in request.data:
            crew_id = request.data['delivery_crew']
            crew_user = get_object_or_404(User, pk=crew_id)
            if not is_delivery_crew(crew_user):
                raise ValidationError({
                    "delivery_crew": ["User is not in the Delivery Crew group."]
                })
            order.delivery_crew = crew_user
        
        # Update status if provided
        if 'status' in request.data:
            order.status = bool(int(request.data['status'])) if isinstance(request.data['status'], str) else bool(request.data['status'])
        
        order.save()
        
        serializer = self.get_serializer(order)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def destroy(self, request, *args, **kwargs):
        """Delete order - managers/admins only"""
        if not is_manager(request.user):
            raise PermissionDenied("Only managers or administrators may delete orders.")
        return super().destroy(request, *args, **kwargs)
