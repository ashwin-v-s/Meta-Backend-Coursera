"""
Custom permission classes and helper functions for role-based access control.
"""

from rest_framework.permissions import BasePermission

# Group name constants
MANAGER_GROUP = "Manager"
DELIVERY_GROUP = "Delivery Crew"


def is_manager(user):
    """
    Check if user is a manager or admin.
    Admin (superuser/staff) or member of the Manager group.
    """
    return bool(
        user and user.is_authenticated and (
            user.is_superuser
            or user.is_staff
            or user.groups.filter(name=MANAGER_GROUP).exists()
        )
    )


def is_delivery_crew(user):
    """
    Check if user is a delivery crew member.
    """
    return bool(
        user and user.is_authenticated
        and user.groups.filter(name=DELIVERY_GROUP).exists()
    )


class IsManager(BasePermission):
    """
    Permission class that allows only managers and admins.
    """
    message = "Only managers or administrators may perform this action."

    def has_permission(self, request, view):
        return is_manager(request.user)


class IsDeliveryCrew(BasePermission):
    """
    Permission class that allows only delivery crew members.
    """
    message = "Only delivery crew members may perform this action."

    def has_permission(self, request, view):
        return is_delivery_crew(request.user)


class IsManagerOrReadOnly(BasePermission):
    """
    Permission class that allows read-only access to all authenticated users,
    but write access only to managers and admins.
    """
    message = "Only managers or administrators may modify this resource."

    def has_permission(self, request, view):
        # Read permissions are allowed to any authenticated user
        if request.method in ('GET', 'HEAD', 'OPTIONS'):
            return request.user and request.user.is_authenticated
        
        # Write permissions are only allowed to managers/admins
        return is_manager(request.user)
