# Little Lemon API — Question 2
## Customer Menu, Cart, and Order Workflow

> **Conventions used throughout this document**
> - Base URL: `http://127.0.0.1:8000`
> - Tokens and passwords are **placeholders** (`<CUSTOMER_TOKEN>`, `<password>`). No real credentials appear here.
> - Status codes: **401** = not authenticated, **403** = authenticated but not allowed / not the owner, **400** = validation error, **404** = not found.
> - Workflow order: **registration → login → menu discovery → filtering/sorting/pagination → cart → order creation → order history**.
> - Code excerpts are short and focused; adapt model/serializer/URL names to your own project.

### Endpoint overview

| Step | Endpoint | Methods |
|---|---|---|
| Register | `/api/users` | POST |
| Login (token) | `/api/token/login/` | POST |
| Menu list / detail | `/api/menu-items`, `/api/menu-items/{id}` | GET |
| Categories | `/api/categories` | GET |
| Cart | `/api/cart/menu-items` | GET, POST, DELETE |
| Orders | `/api/orders`, `/api/orders/{orderId}` | GET, POST / GET |

### `settings.py` (relevant excerpt)

```python
INSTALLED_APPS = [
    # ...
    "rest_framework",
    "rest_framework.authtoken",
    "django_filters",
    "djoser",
    "LittleLemonAPI",
]

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.TokenAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
    "DEFAULT_FILTER_BACKENDS": [
        "django_filters.rest_framework.DjangoFilterBackend",
        "rest_framework.filters.SearchFilter",
        "rest_framework.filters.OrderingFilter",
    ],
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 3,
}

DJOSER = {"USER_ID_FIELD": "username"}
```

---

# Part A — Customer Registration and Authentication

### Endpoints and methods
- **Registration:** `POST /api/users` (Djoser user-create endpoint)
- **Token login:** `POST /api/token/login/`

### Role(s) performing the operation
An **anonymous visitor** registering, who becomes a **customer**. A new user belongs to no group, so the default role is Customer. Managers, delivery crew and admins can log in the same way, but they are promoted separately by a manager/admin (not through registration).

### Authentication / permission requirements
- Registration and token login are the only endpoints open to unauthenticated users (`AllowAny`, set by Djoser).
- Every other endpoint in this workflow requires a valid token.

### Registration fields

| Field | Required | Notes |
|---|---|---|
| `username` | Yes | Must be unique |
| `email` | Yes (recommended) | Valid email format |
| `password` | Yes | Runs through Django's password validators; stored **hashed**, never returned |

**Request**

```http
POST /api/users HTTP/1.1
Content-Type: application/json

{
  "username": "new_customer",
  "email": "customer@example.com",
  "password": "<password>"
}
```

**Success — `201 Created`** (password is never included):

```json
{ "email": "customer@example.com", "username": "new_customer", "id": 12 }
```

**Validation errors — `400 Bad Request`**

```json
{ "username": ["A user with that username already exists."] }
```
```json
{ "password": ["This password is too common."] }
```

### Token login

**Request**

```http
POST /api/token/login/ HTTP/1.1
Content-Type: application/json

{ "username": "new_customer", "password": "<password>" }
```

**Success — `200 OK`**

```json
{ "auth_token": "<CUSTOMER_TOKEN>" }
```

**Failure — `400 Bad Request`**

```json
{ "non_field_errors": ["Unable to log in with provided credentials."] }
```

### Using the token

```http
GET /api/menu-items HTTP/1.1
Authorization: Token <CUSTOMER_TOKEN>
```

Without the header: `401` — `{"detail": "Authentication credentials were not provided."}`.
With a bad token: `401` — `{"detail": "Invalid token."}`.

### How the backend identifies `request.user`
1. DRF's `TokenAuthentication` reads the `Authorization: Token <key>` header.
2. It looks up that key in the `authtoken_token` table.
3. It returns `(token.user, token)`, which DRF stores as `request.user` and `request.auth`.
4. If no valid token is found, `request.user` is `AnonymousUser`, and `IsAuthenticated` rejects the request with `401`.

Every view then uses `request.user` (never a `user` value from the request body) to decide whose cart or orders to read and write.

### Optional: "who am I?" check

```http
GET /api/users/me/ HTTP/1.1
Authorization: Token <CUSTOMER_TOKEN>
```
```json
{ "id": 12, "username": "new_customer", "email": "customer@example.com" }
```
(Some course setups expose this as `/api/users/users/me/`.)

---

# Part B — Menu Discovery, Filtering, Sorting, and Pagination

### Endpoints and methods

| Purpose | Endpoint | Method | Success |
|---|---|---|---|
| List menu items | `/api/menu-items` | GET | `200` |
| Single item detail | `/api/menu-items/{id}` | GET | `200` (`404` if unknown) |
| Categories | `/api/categories` | GET | `200` |

### Role(s)
Any authenticated user. For this workflow, the **customer**.

### Authentication / permission requirements
- Valid token required (`401` otherwise).
- Customers have **read-only** access; `POST`, `PUT`, `PATCH`, `DELETE` on menu items or categories return `403` (those are manager/admin operations).

### Browsing

**List items**

```http
GET /api/menu-items HTTP/1.1
Authorization: Token <CUSTOMER_TOKEN>
```
```json
{
  "count": 6,
  "next": "http://127.0.0.1:8000/api/menu-items?page=2",
  "previous": null,
  "results": [
    { "id": 1, "title": "Greek Salad",  "price": "12.00", "featured": false, "category": {"id": 1, "slug": "starters", "title": "Starters"} },
    { "id": 2, "title": "Bruschetta",   "price": "8.50",  "featured": false, "category": {"id": 1, "slug": "starters", "title": "Starters"} },
    { "id": 3, "title": "Pasta",        "price": "15.00", "featured": true,  "category": {"id": 2, "slug": "mains",    "title": "Mains"} }
  ]
}
```

**Single item detail**

```http
GET /api/menu-items/3 HTTP/1.1
Authorization: Token <CUSTOMER_TOKEN>
```
```json
{ "id": 3, "title": "Pasta", "price": "15.00", "featured": true,
  "category": {"id": 2, "slug": "mains", "title": "Mains"} }
```

**Categories**

```http
GET /api/categories HTTP/1.1
Authorization: Token <CUSTOMER_TOKEN>
```
```json
{
  "count": 3, "next": null, "previous": null,
  "results": [
    {"id": 1, "slug": "starters", "title": "Starters"},
    {"id": 2, "slug": "mains",    "title": "Mains"},
    {"id": 3, "slug": "desserts", "title": "Desserts"}
  ]
}
```

### View configuration (filtering, searching, ordering, pagination)

```python
from rest_framework import generics
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import IsAuthenticated, SAFE_METHODS

from .models import MenuItem
from .permissions import IsManager
from .serializers import MenuItemSerializer


class MenuPagination(PageNumberPagination):
    page_size = 3                          # default
    page_size_query_param = "perpage"      # optional: ?perpage=2
    max_page_size = 50


class MenuItemsView(generics.ListCreateAPIView):
    queryset = MenuItem.objects.select_related("category").order_by("id")
    serializer_class = MenuItemSerializer
    pagination_class = MenuPagination

    filterset_fields = ["category__title", "featured"]      # ?category__title=Desserts
    search_fields = ["title", "category__title"]            # ?search=pasta
    ordering_fields = ["price", "title"]                    # ?ordering=price or -price

    def get_permissions(self):
        if self.request.method in SAFE_METHODS:
            return [IsAuthenticated()]
        return [IsAuthenticated(), IsManager()]     # writes: manager/admin only
```

### Query parameters

| Goal | Parameter | Example |
|---|---|---|
| Filter by category | `category__title` | `?category__title=Desserts` |
| Filter featured items | `featured` | `?featured=true` |
| Search by text | `search` | `?search=pasta` |
| Sort ascending by price | `ordering=price` | `?ordering=price` |
| Sort descending by price | `ordering=-price` | `?ordering=-price` |
| Page number | `page` | `?page=2` |
| Page size (optional) | `perpage` | `?perpage=2` |

Parameters can be combined, e.g. `?category__title=Mains&ordering=-price&page=1`.

### Representative request 1 — filtering + sorting

```http
GET /api/menu-items?category__title=Desserts&ordering=price HTTP/1.1
Authorization: Token <CUSTOMER_TOKEN>
```
```http
HTTP/1.1 200 OK
{
  "count": 2,
  "next": null,
  "previous": null,
  "results": [
    { "id": 6, "title": "Ice Cream",    "price": "5.00", "featured": false, "category": {"id": 3, "slug": "desserts", "title": "Desserts"} },
    { "id": 4, "title": "Lemon Dessert", "price": "6.50", "featured": false, "category": {"id": 3, "slug": "desserts", "title": "Desserts"} }
  ]
}
```
Only Desserts are returned, cheapest first.

**Search example**

```http
GET /api/menu-items?search=pasta HTTP/1.1
Authorization: Token <CUSTOMER_TOKEN>
```
Returns `200` with only items whose title or category contains "pasta" (an empty `results` list, not an error, if nothing matches).

### Representative request 2 — pagination

```http
GET /api/menu-items?page=2 HTTP/1.1
Authorization: Token <CUSTOMER_TOKEN>
```
```http
HTTP/1.1 200 OK
{
  "count": 6,
  "next": null,
  "previous": "http://127.0.0.1:8000/api/menu-items",
  "results": [
    { "id": 4, "title": "Lemon Dessert", "price": "6.50",  "featured": false, "category": {"id": 3, "slug": "desserts", "title": "Desserts"} },
    { "id": 5, "title": "Grilled Fish",  "price": "22.00", "featured": false, "category": {"id": 2, "slug": "mains",    "title": "Mains"} },
    { "id": 6, "title": "Ice Cream",     "price": "5.00",  "featured": false, "category": {"id": 3, "slug": "desserts", "title": "Desserts"} }
  ]
}
```

With six items and a page size of 3, there are two pages. DRF omits `?page=1` from the `previous` link of page 2.

### Validation / restriction examples

| Case | Result |
|---|---|
| `?page=99` (beyond the last page) | `404` — `{"detail": "Invalid page."}` |
| `?ordering=secret_field` (not in `ordering_fields`) | Ignored; default ordering is used (`200`) |
| Customer sends `POST /api/menu-items` | `403` — `{"detail": "Only managers or administrators may perform this action."}` |
| No token | `401` |

---

# Part C — Customer Cart

### Endpoint and methods

| Operation | Endpoint | Method | Success |
|---|---|---|---|
| View my cart | `/api/cart/menu-items` | GET | `200 OK` |
| Add an item | `/api/cart/menu-items` | POST | `201 Created` |
| Clear my cart | `/api/cart/menu-items` | DELETE | `204 No Content` (or `200` with a message) |

### Role(s)
Authenticated **customers**. Each user has exactly one logical cart, made up of the `Cart` rows where `user == request.user`.

### Authentication / permission requirements
- Valid token required (`401` otherwise).
- All reads and writes are scoped to `request.user`; one user can never read, add to or clear another user's cart.

### Client-supplied vs backend-computed fields

| Field | Who sets it | Notes |
|---|---|---|
| `menuitem_id` | **Client** | ID of the menu item to add (must exist) |
| `quantity` | **Client** | Positive integer, validated (≥ 1) |
| `unit_price` | **Backend** | Copied from `MenuItem.price` at add time |
| `price` | **Backend** | `unit_price × quantity` |
| `user` | **Backend** | Always `request.user`, never read from the body |

If a client sends `user`, `unit_price` or `price`, they are **ignored** (read-only in the serializer). If your serializer names the write field `menuitem` instead of `menuitem_id`, adapt the examples accordingly.

### Why creating cart items for another user must be blocked
If the API accepted a `user` field from the body, any customer could stuff items into someone else's cart (which would then be ordered on that person's account), view or empty their cart, or probe which accounts exist. Prices could likewise be forged if the client supplied `unit_price` or `price`. So ownership comes from the token (`request.user`), and prices come from the database.

### Representative requests / responses

**Add an item**

```http
POST /api/cart/menu-items HTTP/1.1
Authorization: Token <CUSTOMER_TOKEN>
Content-Type: application/json

{ "menuitem_id": 1, "quantity": 2 }
```
```http
HTTP/1.1 201 Created
{
  "id": 21,
  "menuitem": { "id": 1, "title": "Greek Salad" },
  "quantity": 2,
  "unit_price": "12.00",
  "price": "24.00"
}
```

**View the cart**

```http
GET /api/cart/menu-items HTTP/1.1
Authorization: Token <CUSTOMER_TOKEN>
```
```http
HTTP/1.1 200 OK
[
  { "id": 21, "menuitem": {"id": 1, "title": "Greek Salad"}, "quantity": 2, "unit_price": "12.00", "price": "24.00" },
  { "id": 22, "menuitem": {"id": 3, "title": "Pasta"},       "quantity": 1, "unit_price": "15.00", "price": "15.00" }
]
```

**Clear the cart**

```http
DELETE /api/cart/menu-items HTTP/1.1
Authorization: Token <CUSTOMER_TOKEN>
```
```http
HTTP/1.1 204 No Content
```
Only the caller's rows are deleted.

### Validation and security examples

**Forged ownership/price is ignored** — the response shows the real user's cart row with the real price:

```http
POST /api/cart/menu-items HTTP/1.1
Authorization: Token <CUSTOMER_TOKEN>
Content-Type: application/json

{ "menuitem_id": 1, "quantity": 1, "user": 99, "unit_price": "0.01", "price": "0.01" }
```
```http
HTTP/1.1 201 Created
{ "id": 23, "menuitem": {"id": 1, "title": "Greek Salad"}, "quantity": 1, "unit_price": "12.00", "price": "12.00" }
```

| Case | Result |
|---|---|
| `menuitem_id` doesn't exist | `400` — `{"menuitem_id": ["Invalid pk \"999\" - object does not exist."]}` |
| `quantity` is `0`, negative, or missing | `400` — `{"quantity": ["Quantity must be at least 1."]}` |
| Item already in cart | `400` — `{"detail": "This item is already in your cart."}` |
| No token | `401` |

### Code excerpt

```python
from rest_framework import generics, serializers, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Cart, MenuItem
from .serializers import MenuItemSerializer


class CartSerializer(serializers.ModelSerializer):
    menuitem = MenuItemSerializer(read_only=True)
    menuitem_id = serializers.PrimaryKeyRelatedField(
        queryset=MenuItem.objects.all(), source="menuitem", write_only=True
    )

    class Meta:
        model = Cart
        fields = ["id", "menuitem", "menuitem_id", "quantity", "unit_price", "price"]
        read_only_fields = ["unit_price", "price"]          # backend-computed

    def validate_quantity(self, value):
        if value < 1:
            raise serializers.ValidationError("Quantity must be at least 1.")
        return value


class CartView(generics.ListCreateAPIView):
    serializer_class = CartSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = None

    def get_queryset(self):
        return Cart.objects.filter(user=self.request.user).select_related("menuitem")

    def perform_create(self, serializer):
        menuitem = serializer.validated_data["menuitem"]
        quantity = serializer.validated_data["quantity"]
        if Cart.objects.filter(user=self.request.user, menuitem=menuitem).exists():
            raise serializers.ValidationError({"detail": "This item is already in your cart."})
        serializer.save(
            user=self.request.user,                    # ownership from the token
            unit_price=menuitem.price,                 # price from the database
            price=menuitem.price * quantity,
        )

    def delete(self, request, *args, **kwargs):
        Cart.objects.filter(user=request.user).delete()   # only my cart
        return Response(status=status.HTTP_204_NO_CONTENT)
```

```python
# urls.py
path("api/cart/menu-items", CartView.as_view()),
```

---

# Part D — Creating and Retrieving Customer Orders

### Endpoints and methods

| Operation | Endpoint | Method | Success |
|---|---|---|---|
| Place an order from my cart | `/api/orders` | POST | `201 Created` |
| List my orders | `/api/orders` | GET | `200 OK` |
| Retrieve one of my orders | `/api/orders/{orderId}` | GET | `200 OK` |

### Role(s)
Authenticated **customers**. (Manager/crew behaviour on the same endpoints is covered in Question 1, Part D.)

### Authentication / permission requirements
- Valid token required (`401` otherwise).
- A customer may only see and create orders for **themselves**.

### Order-creation workflow (`POST /api/orders`)
1. **Identify the authenticated user** — `request.user` from the token.
2. **Fetch the user's cart items** — `Cart.objects.filter(user=request.user)`.
3. **Reject an empty cart** — `400`.
4. **Create the `Order`** — `user=request.user`, `status=0`, `delivery_crew=None`, `date=today`.
5. **Create `OrderItem` rows** — copy `menuitem`, `quantity`, `unit_price`, `price` from each cart row.
6. **Calculate the total** — sum of the cart items' `price` values (computed on the server).
7. **Clear the cart** — delete the user's cart rows.
8. Steps 4–7 run inside `transaction.atomic()` so a failure part-way leaves no half-created order and does not lose the cart.

The request needs **no body**; the client does not send the user, items, prices, total or status.

### Representative request / response

```http
POST /api/orders HTTP/1.1
Authorization: Token <CUSTOMER_TOKEN>
```
```http
HTTP/1.1 201 Created
{
  "id": 7,
  "user": "new_customer",
  "delivery_crew": null,
  "status": 0,
  "total": "39.00",
  "date": "2026-11-30",
  "order_items": [
    { "menuitem": "Greek Salad", "quantity": 2, "unit_price": "12.00", "price": "24.00" },
    { "menuitem": "Pasta",       "quantity": 1, "unit_price": "15.00", "price": "15.00" }
  ]
}
```

After this, `GET /api/cart/menu-items` returns `[]`.

**Invalid request — empty cart**

```http
POST /api/orders HTTP/1.1
Authorization: Token <CUSTOMER_TOKEN>
```
```http
HTTP/1.1 400 Bad Request
{ "detail": "Your cart is empty. Add items before placing an order." }
```

### Order history

**List my orders**

```http
GET /api/orders HTTP/1.1
Authorization: Token <CUSTOMER_TOKEN>
```
```http
HTTP/1.1 200 OK
[
  { "id": 7, "user": "new_customer", "delivery_crew": null, "status": 0, "total": "39.00", "date": "2026-11-30" }
]
```
Only orders with `user == request.user` are returned; other customers' orders never appear.

**Retrieve a single owned order**

```http
GET /api/orders/7 HTTP/1.1
Authorization: Token <CUSTOMER_TOKEN>
```
Returns `200` with the order and its `order_items`.

### Blocking access to another customer's order

```http
GET /api/orders/3 HTTP/1.1          # order 3 belongs to a different customer
Authorization: Token <CUSTOMER_TOKEN>
```
```http
HTTP/1.1 403 Forbidden
{ "detail": "You do not have access to this order." }
```

| Case | Result |
|---|---|
| Order id belongs to someone else | `403 Forbidden` (nothing about the order is revealed) |
| Order id does not exist | `404 Not Found` |
| Non-numeric id (`/api/orders/abc`) | `404` (the URL converter doesn't match) |
| `PUT`/`PATCH`/`DELETE` as a customer | `403` — customers cannot modify orders |
| No token | `401` |

Some teams return `404` instead of `403` for another user's order so that order IDs can't be enumerated. Either is acceptable as long as no data leaks; this document uses `403` to make the ownership rule explicit.

### Code excerpt

```python
from datetime import date

from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Cart, Order, OrderItem
from .permissions import is_manager, is_delivery_crew
from .serializers import OrderSerializer


class OrderListView(generics.ListCreateAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if is_manager(user):
            return Order.objects.all()
        if is_delivery_crew(user):
            return Order.objects.filter(delivery_crew=user)
        return Order.objects.filter(user=user)               # customer: own orders only

    def create(self, request, *args, **kwargs):
        user = request.user                                    # 1. identify user
        cart_items = Cart.objects.filter(user=user).select_related("menuitem")   # 2. fetch cart

        if not cart_items.exists():
            return Response(
                {"detail": "Your cart is empty. Add items before placing an order."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        with transaction.atomic():
            total = sum(item.price for item in cart_items)     # 6. server-side total
            order = Order.objects.create(                      # 4. create order
                user=user, status=0, delivery_crew=None, total=total, date=date.today()
            )
            OrderItem.objects.bulk_create([                    # 5. create order items
                OrderItem(
                    order=order,
                    menuitem=item.menuitem,
                    quantity=item.quantity,
                    unit_price=item.unit_price,
                    price=item.price,
                )
                for item in cart_items
            ])
            cart_items.delete()                                # 7. clear the cart

        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)


class OrderDetailView(generics.RetrieveAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        order = get_object_or_404(Order, pk=self.kwargs["pk"])         # 404 if unknown
        user = self.request.user
        if is_manager(user) or order.user_id == user.id or (
            is_delivery_crew(user) and order.delivery_crew_id == user.id
        ):
            return order
        raise PermissionDenied("You do not have access to this order.")   # 403
```

> Placing orders is open to any authenticated user from their own cart. If your brief limits ordering to customers, add a check that rejects managers/crew with `403`.

```python
# urls.py
path("api/orders", OrderListView.as_view()),
path("api/orders/<int:pk>", OrderDetailView.as_view()),
```

(For `PUT`/`PATCH`/`DELETE` on `/api/orders/{id}`, which are manager/crew operations, extend the view as shown in Question 1, Part D.)

---

## How authentication, menu, cart, and order endpoints fit together

The customer journey is a chain in which each step depends on the one before it and on the identity established at the start. Registration (`POST /api/users`) creates the account, and token login (`POST /api/token/login/`) exchanges credentials for a token that is sent as `Authorization: Token <token>` on every later request; from that point, `request.user` is derived on the server from the token. The customer then browses the read-only menu endpoints, using filtering, search, ordering and pagination to find items, and adds chosen items to a personal cart. The cart stores the client's `menuitem_id` and `quantity`, while the backend assigns `user`, `unit_price` and `price` so ownership and pricing can't be forged. Finally, `POST /api/orders` turns that cart into an order, copying items into order items, computing the total, and clearing the cart in one atomic step. Order history endpoints return only the caller's own orders, and requests for another customer's order are blocked with `403`. Authentication establishes *who* is calling; role checks, ownership filtering and server-computed fields ensure each customer can only do what they should, to data that belongs to them.
