"""
URL configuration for LittleLemonAPI.
"""

from django.urls import path
from . import views

urlpatterns = [
    # User group management endpoints
    path('groups/manager/users', views.ManagerUsersView.as_view(), name='manager-users'),
    path('groups/manager/users/<int:pk>', views.ManagerUserDetailView.as_view(), name='manager-user-detail'),
    path('groups/delivery-crew/users', views.DeliveryCrewUsersView.as_view(), name='delivery-crew-users'),
    path('groups/delivery-crew/users/<int:pk>', views.DeliveryCrewUserDetailView.as_view(), name='delivery-crew-user-detail'),
    
    # Category endpoints
    path('categories', views.CategoryListView.as_view(), name='category-list'),
    
    # Menu item endpoints
    path('menu-items', views.MenuItemsView.as_view(), name='menu-items'),
    path('menu-items/<int:pk>', views.SingleMenuItemView.as_view(), name='menu-item-detail'),
    
    # Cart endpoints
    path('cart/menu-items', views.CartView.as_view(), name='cart'),
    
    # Order endpoints
    path('orders', views.OrderListView.as_view(), name='orders'),
    path('orders/<int:pk>', views.OrderDetailView.as_view(), name='order-detail'),
]
