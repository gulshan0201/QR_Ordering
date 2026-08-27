from rest_framework.permissions import BasePermission
from .models import User


class _RolePermission(BasePermission):
    role = None
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated
                    and request.user.role == self.role)


class IsAdmin(_RolePermission):     role = User.Role.ADMIN
class IsManager(_RolePermission):   role = User.Role.MANAGER
class IsChef(_RolePermission):      role = User.Role.CHEF
class IsWaiter(_RolePermission):    role = User.Role.WAITER
class IsCashier(_RolePermission):   role = User.Role.CASHIER
class IsCustomer(_RolePermission):  role = User.Role.CUSTOMER


class IsStaffUser(BasePermission):
    """Any non-customer role."""
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated
                    and request.user.is_staff_role)


class IsAdminOrManager(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated
                    and request.user.role in {User.Role.ADMIN, User.Role.MANAGER})
