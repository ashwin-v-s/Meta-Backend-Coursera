# Little Lemon API — Question 1
## Authentication, Permissions, Menu Management, and Delivery Operations

> **Conventions used throughout this document**
> - Base URL: `http://127.0.0.1:8000`
> - Tokens, usernames and passwords are **placeholders** (`<MANAGER_TOKEN>`, `<password>`). No real credentials appear here.
> - Status-code convention: **401** = not authenticated (missing/invalid token), **403** = authenticated but not allowed (wrong role or not the owner), **400** = validation error, **404** = resource not found.
> - Code excerpts are short and focused; adapt names (models, serializers, URL names) to your own project.

---

## Shared building blocks (referenced by Parts A–D)

### `settings.py` (relevant excerpt)

```python
INSTALLED_APPS = [
    # ...
    "rest_framework",
    "rest_framework.authtoken",   # token table
    "djoser",                     # registration + token login endpoints
    "LittleLemonAPI",
]

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.TokenAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",   # secure by default
    ],
}

DJOSER = {"USER_ID_FIELD": "username"}
```

### `permissions.py` — role helpers

```python
from rest_framework.permissions import BasePermission

MANAGER_GROUP = "Manager"
DELIVERY_GROUP = "Delivery Crew"


def is_manager(user):
    """Admin (superuser/staff) or member of the Manager group."""
    return bool(
        user and user.is_authenticated and (
            user.is_superuser
            or user.is_staff
            or user.groups.filter(name=MANAGER_GROUP).exists()
        )
    )


def is_delivery_crew(user):
    return bool(
        user and user.is_authenticated
        and user.groups.filter(name=DELIVERY_GROUP).exists()
    )


class IsManager(BasePermission):
    """Allows Manager group members and admins."""
    message = "Only managers or administrators may perform this action."

    def has_permission(self, request, view):
        return is_manager(request.user)


class IsDeliveryCrew(BasePermission):
    message = "Only delivery crew members may perform this action."

    def has_permission(self, request, view):
        return is_delivery_crew(request.user)
```

### Endpoint overview for Question 1

| Endpoint | Methods | Who |
|---|---|---|
| `/api/token/login/` | POST | Anyone with valid credentials |
| `/api/groups/manager/users` | GET, POST | Manager, Admin |
| `/api/groups/manager/users/{userId}` | DELETE | Manager, Admin |
| `/api/groups/delivery-crew/users` | GET, POST | Manager, Admin |
| `/api/groups/delivery-crew/users/{userId}` | DELETE | Manager, Admin |
| `/api/menu-items` | GET (all roles), POST (Manager/Admin) | see Part C |
| `/api/menu-items/{menuItem}` | GET (all roles), PUT/PATCH/DELETE (Manager/Admin) | see Part C |
| `/api/orders` | GET (role-scoped) | see Part D |
| `/api/orders/{orderId}` | GET, PUT, PATCH, DELETE (role-scoped) | see Part D |

---

# Part A — Authentication and Roles

### Endpoint and method
- **Token generation:** `POST /api/token/login/` (provided by Djoser's `djoser.urls.authtoken`, included under `api/`).
- Alternative without Djoser: DRF's built-in `obtain_auth_token` view (`POST /api-token-auth/`).

### Role(s) performing the operation
Any registered user — customer, delivery crew member, manager, or admin. Logging in does not require a role; the role matters only when the token is later used on a protected endpoint.

### Credentials supplied
A JSON (or form) body with `username` and `password`:

```http
POST /api/token/login/ HTTP/1.1
Content-Type: application/json

{
  "username": "manager_user",
  "password": "<password>"
}
```

**Success — `200 OK`:**

```json
{ "auth_token": "<MANAGER_TOKEN>" }
```

**Validation failure — `400 Bad Request`** (wrong username/password):

```json
{ "non_field_errors": ["Unable to log in with provided credentials."] }
```

### How the token is sent in protected requests
In the `Authorization` header, using the `Token` keyword (matching `TokenAuthentication`):

```http
GET /api/menu-items HTTP/1.1
Authorization: Token <MANAGER_TOKEN>
```

```bash
curl -H "Authorization: Token <MANAGER_TOKEN>" http://127.0.0.1:8000/api/menu-items
```

`TokenAuthentication` looks the key up in the `authtoken_token` table and sets `request.user` to the token's owner. Behaviour when it fails:

| Situation | Result |
|---|---|
| No `Authorization` header | `401` — `{"detail": "Authentication credentials were not provided."}` |
| Malformed / unknown token | `401` — `{"detail": "Invalid token."}` |
| Valid token, wrong role | `403` — `{"detail": "You do not have permission to perform this action."}` |

### How roles are distinguished

| Role | How it is represented | Check |
|---|---|---|
| **Admin** | `is_superuser` or `is_staff` on the `User` | `user.is_superuser or user.is_staff` |
| **Manager** | Member of Django Group **`Manager`** | `user.groups.filter(name="Manager").exists()` |
| **Delivery Crew** | Member of Django Group **`Delivery Crew`** | `user.groups.filter(name="Delivery Crew").exists()` |
| **Customer** | **Default role**: authenticated user in *neither* group (and not admin) | `not is_manager(user) and not is_delivery_crew(user)` |

Create the groups once (data migration, admin site, or shell):

```python
from django.contrib.auth.models import Group
Group.objects.get_or_create(name="Manager")
Group.objects.get_or_create(name="Delivery Crew")
```

### Authorization restriction (evidence)
A customer's token is valid for authentication, but calling a manager-only endpoint is rejected:

```http
GET /api/groups/manager/users HTTP/1.1
Authorization: Token <CUSTOMER_TOKEN>
```
```http
HTTP/1.1 403 Forbidden
{ "detail": "Only managers or administrators may perform this action." }
```

**Key point:** roles are always evaluated **on the server** from the database (the token → user → groups chain). The client can never "claim" a role in a request body or header.

---

# Part B — User-Group Management

### Endpoints and methods

| Endpoint | Method | Purpose | Success |
|---|---|---|---|
| `/api/groups/manager/users` | GET | List all users in the Manager group | `200 OK` |
| `/api/groups/manager/users` | POST | Add a user (by `username`) to the Manager group | `201 Created` |
| `/api/groups/manager/users/{userId}` | DELETE | Remove a user from the Manager group | `200 OK` (or `204`) |
| `/api/groups/delivery-crew/users` | GET | List all users in the Delivery Crew group | `200 OK` |
| `/api/groups/delivery-crew/users` | POST | Add a user to the Delivery Crew group | `201 Created` |
| `/api/groups/delivery-crew/users/{userId}` | DELETE | Remove a user from Delivery Crew | `200 OK` (or `204`) |

### Role(s) performing the operation
**Managers** and **Admins** only (`IsAuthenticated` + `IsManager`).

### Authentication / permission requirements
- A valid token is required (`401` otherwise).
- The token's user must be a manager or admin (`403` otherwise).

### Representative request + expected result

**Add a user to the Delivery Crew group**

```http
POST /api/groups/delivery-crew/users HTTP/1.1
Authorization: Token <MANAGER_TOKEN>
Content-Type: application/json

{ "username": "crew_user_1" }
```
```http
HTTP/1.1 201 Created
{ "message": "User added to the Delivery Crew group." }
```

**List managers**

```http
GET /api/groups/manager/users HTTP/1.1
Authorization: Token <MANAGER_TOKEN>
```
```http
HTTP/1.1 200 OK
[
  { "id": 2, "username": "manager_user", "email": "manager@example.com" }
]
```

### Validation and error behaviour

| Case | Result |
|---|---|
| `username` missing from body | `400` — `{"username": ["This field is required."]}` |
| `username` does not exist | `404` — `{"detail": "Not found."}` |
| DELETE a `userId` that doesn't exist (or isn't in the group) | `404` |

### Unauthorized attempt (evidence)

```http
POST /api/groups/manager/users HTTP/1.1
Authorization: Token <CUSTOMER_TOKEN>
Content-Type: application/json

{ "username": "customer_user" }     # customer trying to promote themselves
```
```http
HTTP/1.1 403 Forbidden
{ "detail": "Only managers or administrators may perform this action." }
```
No token at all returns `401`. Because the check happens before the view logic runs, **no group membership changes** and nobody can self-promote.

### Code excerpt

```python
from django.contrib.auth.models import Group, User
from django.shortcuts import get_object_or_404
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import status

from .permissions import IsManager
from .serializers import UserSerializer


class GroupUsersView(APIView):
    permission_classes = [IsAuthenticated, IsManager]
    group_name = None          # set in subclasses

    def get(self, request):
        users = User.objects.filter(groups__name=self.group_name)
        return Response(UserSerializer(users, many=True).data)       # 200

    def post(self, request):
        username = request.data.get("username")
        if not username:
            return Response({"username": ["This field is required."]},
                            status=status.HTTP_400_BAD_REQUEST)
        user = get_object_or_404(User, username=username)             # 404 if unknown
        Group.objects.get(name=self.group_name).user_set.add(user)
        return Response({"message": f"User added to the {self.group_name} group."},
                        status=status.HTTP_201_CREATED)


class GroupUserDetailView(APIView):
    permission_classes = [IsAuthenticated, IsManager]
    group_name = None

    def delete(self, request, pk):
        user = get_object_or_404(User, pk=pk)
        Group.objects.get(name=self.group_name).user_set.remove(user)
        return Response({"message": "User removed."}, status=status.HTTP_200_OK)


class ManagerUsersView(GroupUsersView):         group_name = "Manager"
class DeliveryCrewUsersView(GroupUsersView):    group_name = "Delivery Crew"
class ManagerUserDetailView(GroupUserDetailView):      group_name = "Manager"
class DeliveryCrewUserDetailView(GroupUserDetailView): group_name = "Delivery Crew"
```

```python
# urls.py
path("api/groups/manager/users", ManagerUsersView.as_view()),
path("api/groups/manager/users/<int:pk>", ManagerUserDetailView.as_view()),
path("api/groups/delivery-crew/users", DeliveryCrewUsersView.as_view()),
path("api/groups/delivery-crew/users/<int:pk>", DeliveryCrewUserDetailView.as_view()),
```

---

# Part C — Menu Management

### Endpoints and methods
- `/api/menu-items` — `GET`, `POST`
- `/api/menu-items/{menuItem}` — `GET`, `PUT`, `PATCH`, `DELETE`

### Role(s) performing the operations
Customers, Delivery Crew, Managers, Admins — with different rights.

### Authentication / permission requirements
- All requests require a valid token (`401` otherwise).
- **Read** (`GET`): any authenticated user.
- **Write** (`POST`, `PUT`, `PATCH`, `DELETE`): Manager or Admin only.

### Differences by role

| Operation | Endpoint & method | Customer / Delivery Crew | Manager / Admin |
|---|---|---|---|
| Retrieve all items | `GET /api/menu-items` | `200 OK` | `200 OK` |
| Retrieve one item | `GET /api/menu-items/{id}` | `200 OK` (`404` if id unknown) | `200 OK` |
| Create item | `POST /api/menu-items` | `403 Forbidden` | `201 Created` |
| Update item (full) | `PUT /api/menu-items/{id}` | `403 Forbidden`* | `200 OK` |
| Update item (partial) | `PATCH /api/menu-items/{id}` | `403 Forbidden`* | `200 OK` |
| Change `featured` (item of the day) | `PATCH /api/menu-items/{id}` with `{"featured": true}` | `403 Forbidden`* | `200 OK` |
| Delete item | `DELETE /api/menu-items/{id}` | `403 Forbidden`* | `204 No Content` (DRF default; `200` if you return a body) |

\* Some course descriptions expect `405 Method Not Allowed` for non-managers on the single-item write methods. Either is defensible: this implementation returns `403` consistently because the user is authenticated but not authorized. If your rubric demands `405`, restrict `http_method_names` per role in `initial()` and document the choice.

### Validation / restriction behaviour

| Case | Result |
|---|---|
| Customer or crew sends `POST`/`PUT`/`PATCH`/`DELETE` | `403` — item is **not** modified |
| Manager `POST` with missing `title` or negative `price` | `400` with field errors |
| Manager `POST` with a `category_id` that doesn't exist | `400` — `{"category_id": ["Invalid pk \"99\" - object does not exist."]}` |
| Any `GET`/`PATCH`/`DELETE` with unknown id | `404` |

### Representative request / response

**Manager changes the item of the day**

```http
PATCH /api/menu-items/3 HTTP/1.1
Authorization: Token <MANAGER_TOKEN>
Content-Type: application/json

{ "featured": true }
```
```http
HTTP/1.1 200 OK
{
  "id": 3,
  "title": "Pasta",
  "price": "15.00",
  "featured": true,
  "category": { "id": 2, "slug": "mains", "title": "Mains" }
}
```

**Customer attempts the same call**

```http
PATCH /api/menu-items/3 HTTP/1.1
Authorization: Token <CUSTOMER_TOKEN>
Content-Type: application/json

{ "featured": true }
```
```http
HTTP/1.1 403 Forbidden
{ "detail": "Only managers or administrators may perform this action." }
```

### Code excerpt

```python
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated, SAFE_METHODS

from .models import MenuItem
from .permissions import IsManager
from .serializers import MenuItemSerializer


class MenuPermissionMixin:
    """Read for any authenticated user; write only for managers/admins."""
    def get_permissions(self):
        if self.request.method in SAFE_METHODS:
            return [IsAuthenticated()]
        return [IsAuthenticated(), IsManager()]


class MenuItemsView(MenuPermissionMixin, generics.ListCreateAPIView):
    queryset = MenuItem.objects.select_related("category").all()
    serializer_class = MenuItemSerializer


class SingleMenuItemView(MenuPermissionMixin, generics.RetrieveUpdateDestroyAPIView):
    queryset = MenuItem.objects.select_related("category").all()
    serializer_class = MenuItemSerializer
```

```python
# urls.py
path("api/menu-items", MenuItemsView.as_view()),
path("api/menu-items/<int:pk>", SingleMenuItemView.as_view()),
```

`SAFE_METHODS` is `("GET", "HEAD", "OPTIONS")`; everything else is treated as a write. The `price`/`title`/`featured` constraints live in the serializer/model so every write path is validated.

---

# Part D — Manager and Delivery Crew Order Workflow

### Endpoints and methods
- `/api/orders` — `GET`
- `/api/orders/{orderId}` — `GET`, `PUT`, `PATCH`, `DELETE`

### Order status meaning
`Order.status` is a boolean-style field (default `0`) and `Order.delivery_crew` is a nullable FK to a user.

| `delivery_crew` | `status` | Meaning |
|---|---|---|
| `null` | `0` | New order, not yet assigned |
| assigned | `0` | **Out for delivery** |
| assigned | `1` | **Delivered** |

### Role(s) and what each can do

| Operation | Endpoint & method | Role | Success | Restriction |
|---|---|---|---|---|
| View **all** orders | `GET /api/orders` | Manager, Admin | `200` | Customers see only their own; crew only assigned ones |
| View one order | `GET /api/orders/{id}` | Manager/Admin: any. Crew: assigned only. Customer: own only | `200` | Others → `403` |
| **Assign** delivery crew | `PATCH /api/orders/{id}` with `{"delivery_crew": <userId>}` | Manager, Admin | `200` | Target user must be in the Delivery Crew group, else `400` |
| Mark **out for delivery** | `PATCH` with `{"status": 0}` (crew assigned) | Manager, Admin, assigned crew | `200` | Status must be `0` or `1`, else `400` |
| Mark **delivered** | `PATCH` with `{"status": 1}` | Manager, Admin, assigned crew | `200` | Crew cannot touch an order not assigned to them → `403` |
| Delivery crew **views assigned orders** | `GET /api/orders` | Delivery Crew | `200` | Only `delivery_crew == request.user` |
| Delivery crew **updates status** | `PATCH /api/orders/{id}` with `{"status": 1}` | Delivery Crew | `200` | Only the `status` field is allowed |
| Delete an order | `DELETE /api/orders/{id}` | Manager, Admin | `204` | Others → `403` |

### Authentication / permission requirements
- Valid token required for every call (`401` otherwise).
- The **queryset is role-scoped** (what you may see) and the **update path is field-scoped** (what you may change).

### Preventing delivery crew from modifying restricted fields
A delivery crew member may change **only `status`**. If the body contains anything else (e.g. `delivery_crew`, `total`, `user`), the request is rejected and nothing is saved:

```http
PATCH /api/orders/7 HTTP/1.1
Authorization: Token <CREW_TOKEN>
Content-Type: application/json

{ "status": 1, "delivery_crew": 4 }
```
```http
HTTP/1.1 403 Forbidden
{ "detail": "You are not allowed to modify: ['delivery_crew']." }
```

### Representative request / response

**Manager assigns crew to order 7**

```http
PATCH /api/orders/7 HTTP/1.1
Authorization: Token <MANAGER_TOKEN>
Content-Type: application/json

{ "delivery_crew": 4 }
```
```http
HTTP/1.1 200 OK
{
  "id": 7,
  "user": "customer_user",
  "delivery_crew": "crew_user_1",
  "status": 0,
  "total": "39.00",
  "date": "2026-11-30"
}
```

**Assigned delivery crew marks it delivered**

```http
PATCH /api/orders/7 HTTP/1.1
Authorization: Token <CREW_TOKEN>
Content-Type: application/json

{ "status": 1 }
```
```http
HTTP/1.1 200 OK
{ "id": 7, "delivery_crew": "crew_user_1", "status": 1, "total": "39.00", "date": "2026-11-30" }
```

**Invalid status**

```http
PATCH /api/orders/7 HTTP/1.1
Authorization: Token <CREW_TOKEN>
Content-Type: application/json

{ "status": 5 }
```
```http
HTTP/1.1 400 Bad Request
{ "status": ["Status must be 0 (out for delivery) or 1 (delivered)."] }
```

### Code excerpt

```python
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Order
from .permissions import is_manager, is_delivery_crew
from .serializers import OrderSerializer


class OrderListView(generics.ListAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if is_manager(user):
            return Order.objects.all()                        # manager/admin: everything
        if is_delivery_crew(user):
            return Order.objects.filter(delivery_crew=user)   # crew: assigned only
        return Order.objects.filter(user=user)                # customer: own only


class OrderDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        order = get_object_or_404(Order, pk=self.kwargs["pk"])       # 404 if unknown
        user = self.request.user
        allowed = (
            is_manager(user)
            or order.user_id == user.id
            or (is_delivery_crew(user) and order.delivery_crew_id == user.id)
        )
        if not allowed:
            raise PermissionDenied("You do not have access to this order.")   # 403
        return order

    def update(self, request, *args, **kwargs):
        user = request.user
        if is_manager(user):
            allowed_fields = {"delivery_crew", "status"}
        elif is_delivery_crew(user):
            allowed_fields = {"status"}
        else:
            raise PermissionDenied("Customers cannot modify orders.")

        forbidden = set(request.data.keys()) - allowed_fields
        if forbidden:
            raise PermissionDenied(f"You are not allowed to modify: {sorted(forbidden)}.")

        if "status" in request.data and str(request.data["status"]) not in ("0", "1"):
            raise ValidationError({"status": ["Status must be 0 (out for delivery) or 1 (delivered)."]})

        if "delivery_crew" in request.data:
            crew = get_object_or_404(User, pk=request.data["delivery_crew"])
            if not is_delivery_crew(crew):
                raise ValidationError({"delivery_crew": ["User is not in the Delivery Crew group."]})

        kwargs["partial"] = True          # PUT and PATCH both only touch the allowed fields
        return super().update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        if not is_manager(request.user):
            raise PermissionDenied("Only managers or administrators may delete orders.")
        return super().destroy(request, *args, **kwargs)
```

### Why authentication alone is not enough for authorization

Authentication answers **"who are you?"** (a valid token maps to a user). Authorization answers **"what are you allowed to do?"** Every customer, delivery crew member, and manager has a perfectly valid token, so if the API checked only for authentication, any customer could create menu items, reassign deliveries, or delete other people's orders. Little Lemon therefore layers its checks:

1. **Authentication** — `TokenAuthentication` identifies `request.user` (`401` if it can't).
2. **Role permissions** — group/staff membership decides which operations are allowed (`403` if not).
3. **Object-level / ownership rules** — a customer sees only their own orders; crew only their assigned orders.
4. **Field-level rules** — crew may change `status` only; clients never supply `user`, `total` or prices.

Identity and role are always derived on the server from the token, never trusted from the request payload.
