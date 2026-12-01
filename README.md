# Little Lemon Restaurant API

A comprehensive Django REST Framework API for the Little Lemon restaurant, featuring authentication, role-based access control, menu management, shopping cart, and order processing.

## 🚀 Features

- **Token-based Authentication** using Djoser
- **Role-based Access Control** (Admin, Manager, Delivery Crew, Customer)
- **Menu Management** with categories and items
- **Shopping Cart** functionality
- **Order Management** with delivery workflow
- **Advanced Filtering, Searching, and Pagination**
- **Secure API** with proper permission checks

## 📋 Prerequisites

- Python 3.8+
- pip (Python package manager)

## 🛠️ Installation & Setup

### 1. Clone the repository

```bash
git clone <repository-url>
cd Meta-Backend-Lemon-Project
```

### 2. Create a virtual environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Create user groups

```bash
python manage.py shell
```

Then in the Python shell:

```python
from django.contrib.auth.models import Group
Group.objects.create(name="Manager")
Group.objects.create(name="Delivery Crew")
exit()
```

### 6. Create a superuser (optional)

```bash
python manage.py createsuperuser
```

### 7. Run the development server

```bash
python manage.py runserver
```

The API will be available at `http://127.0.0.1:8000`

## 👥 User Roles

| Role | Description | Permissions |
|------|-------------|-------------|
| **Admin** | Superuser with full access | All operations |
| **Manager** | Restaurant manager | Manage menu, users, orders, delivery crew |
| **Delivery Crew** | Delivery personnel | View assigned orders, update delivery status |
| **Customer** | Default role | Browse menu, manage cart, place orders |

## 🔑 API Endpoints

### Base URL
```
http://127.0.0.1:8000/api/
```

---

## Authentication Endpoints

### Register a new user
```http
POST /api/users
Content-Type: application/json

{
  "username": "new_customer",
  "email": "customer@example.com",
  "password": "securepassword123"
}
```

**Response:** `201 Created`
```json
{
  "id": 1,
  "username": "new_customer",
  "email": "customer@example.com"
}
```

### Login (Get Token)
```http
POST /api/token/login/
Content-Type: application/json

{
  "username": "new_customer",
  "password": "securepassword123"
}
```

**Response:** `200 OK`
```json
{
  "auth_token": "9944b09199c62bcf9418ad846dd0e4bbdfc6ee4b"
}
```

### Use Token in Requests
Add the token to the Authorization header:
```http
Authorization: Token 9944b09199c62bcf9418ad846dd0e4bbdfc6ee4b
```

---

## User Group Management (Manager/Admin Only)

### List Manager users
```http
GET /api/groups/manager/users
Authorization: Token <MANAGER_TOKEN>
```

### Add user to Manager group
```http
POST /api/groups/manager/users
Authorization: Token <MANAGER_TOKEN>
Content-Type: application/json

{
  "username": "john_manager"
}
```

### Remove user from Manager group
```http
DELETE /api/groups/manager/users/{userId}
Authorization: Token <MANAGER_TOKEN>
```

### Delivery Crew Management
Same endpoints but replace `manager` with `delivery-crew`:
- `GET /api/groups/delivery-crew/users`
- `POST /api/groups/delivery-crew/users`
- `DELETE /api/groups/delivery-crew/users/{userId}`

---

## Category Endpoints

### List all categories
```http
GET /api/categories
Authorization: Token <TOKEN>
```

**Response:** `200 OK`
```json
{
  "count": 3,
  "next": null,
  "previous": null,
  "results": [
    {"id": 1, "slug": "starters", "title": "Starters"},
    {"id": 2, "slug": "mains", "title": "Mains"},
    {"id": 3, "slug": "desserts", "title": "Desserts"}
  ]
}
```

---

## Menu Item Endpoints

### List menu items
```http
GET /api/menu-items
Authorization: Token <TOKEN>
```

**Query Parameters:**
- `?category__title=Desserts` - Filter by category
- `?featured=true` - Show only featured items
- `?search=pasta` - Search by title or category
- `?ordering=price` - Sort by price (ascending)
- `?ordering=-price` - Sort by price (descending)
- `?page=2` - Pagination
- `?perpage=5` - Items per page

**Response:** `200 OK`
```json
{
  "count": 6,
  "next": "http://127.0.0.1:8000/api/menu-items?page=2",
  "previous": null,
  "results": [
    {
      "id": 1,
      "title": "Greek Salad",
      "price": "12.00",
      "featured": false,
      "category": {
        "id": 1,
        "slug": "starters",
        "title": "Starters"
      }
    }
  ]
}
```

### Get single menu item
```http
GET /api/menu-items/{id}
Authorization: Token <TOKEN>
```

### Create menu item (Manager/Admin only)
```http
POST /api/menu-items
Authorization: Token <MANAGER_TOKEN>
Content-Type: application/json

{
  "title": "Pasta Carbonara",
  "price": "15.50",
  "featured": false,
  "category_id": 2
}
```

### Update menu item (Manager/Admin only)
```http
PATCH /api/menu-items/{id}
Authorization: Token <MANAGER_TOKEN>
Content-Type: application/json

{
  "featured": true
}
```

### Delete menu item (Manager/Admin only)
```http
DELETE /api/menu-items/{id}
Authorization: Token <MANAGER_TOKEN>
```

---

## Cart Endpoints

### View my cart
```http
GET /api/cart/menu-items
Authorization: Token <CUSTOMER_TOKEN>
```

**Response:** `200 OK`
```json
[
  {
    "id": 1,
    "menuitem": {
      "id": 1,
      "title": "Greek Salad",
      "price": "12.00",
      "featured": false,
      "category": {"id": 1, "slug": "starters", "title": "Starters"}
    },
    "quantity": 2,
    "unit_price": "12.00",
    "price": "24.00"
  }
]
```

### Add item to cart
```http
POST /api/cart/menu-items
Authorization: Token <CUSTOMER_TOKEN>
Content-Type: application/json

{
  "menuitem_id": 1,
  "quantity": 2
}
```

**Response:** `201 Created`

### Clear cart
```http
DELETE /api/cart/menu-items
Authorization: Token <CUSTOMER_TOKEN>
```

**Response:** `204 No Content`

---

## Order Endpoints

### List orders
```http
GET /api/orders
Authorization: Token <TOKEN>
```

**Behavior by role:**
- **Customer**: Returns only their own orders
- **Delivery Crew**: Returns orders assigned to them
- **Manager/Admin**: Returns all orders

**Response:** `200 OK`
```json
[
  {
    "id": 1,
    "user": "customer1",
    "delivery_crew": null,
    "status": 0,
    "total": "39.00",
    "date": "2024-11-30",
    "order_items": [
      {
        "id": 1,
        "menuitem": "Greek Salad",
        "quantity": 2,
        "unit_price": "12.00",
        "price": "24.00"
      },
      {
        "id": 2,
        "menuitem": "Pasta",
        "quantity": 1,
        "unit_price": "15.00",
        "price": "15.00"
      }
    ]
  }
]
```

### Create order from cart
```http
POST /api/orders
Authorization: Token <CUSTOMER_TOKEN>
```

**Note:** No body needed. Creates order from current cart items and clears the cart.

**Response:** `201 Created`

### Get single order
```http
GET /api/orders/{id}
Authorization: Token <TOKEN>
```

### Assign delivery crew (Manager/Admin only)
```http
PATCH /api/orders/{id}
Authorization: Token <MANAGER_TOKEN>
Content-Type: application/json

{
  "delivery_crew": 4
}
```

**Note:** User ID 4 must be in the Delivery Crew group.

### Update order status
```http
PATCH /api/orders/{id}
Authorization: Token <CREW_TOKEN or MANAGER_TOKEN>
Content-Type: application/json

{
  "status": 1
}
```

**Status values:**
- `0` = Out for delivery
- `1` = Delivered

**Permissions:**
- **Manager/Admin**: Can update status and assign delivery crew
- **Delivery Crew**: Can only update status (for assigned orders)
- **Customer**: Cannot update orders

### Delete order (Manager/Admin only)
```http
DELETE /api/orders/{id}
Authorization: Token <MANAGER_TOKEN>
```

---

## 🔒 Security & Permissions

### Authentication
All endpoints except registration and login require a valid token in the `Authorization` header.

### Permission Matrix

| Endpoint | Customer | Delivery Crew | Manager/Admin |
|----------|----------|---------------|---------------|
| Register/Login | ✅ | ✅ | ✅ |
| View Menu | ✅ | ✅ | ✅ |
| Manage Menu | ❌ | ❌ | ✅ |
| Manage Cart | ✅ | ❌ | ❌ |
| Create Order | ✅ | ❌ | ✅ |
| View Own Orders | ✅ | - | - |
| View Assigned Orders | - | ✅ | - |
| View All Orders | - | - | ✅ |
| Assign Delivery Crew | ❌ | ❌ | ✅ |
| Update Order Status | ❌ | ✅ (assigned) | ✅ |
| Manage User Groups | ❌ | ❌ | ✅ |

---

## 🧪 Testing the API

### Using cURL

**Register:**
```bash
curl -X POST http://127.0.0.1:8000/api/users \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","email":"test@example.com","password":"testpass123"}'
```

**Login:**
```bash
curl -X POST http://127.0.0.1:8000/api/token/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","password":"testpass123"}'
```

**Get Menu Items:**
```bash
curl -X GET http://127.0.0.1:8000/api/menu-items \
  -H "Authorization: Token YOUR_TOKEN_HERE"
```

### Using Postman or Insomnia

1. Import the base URL: `http://127.0.0.1:8000/api/`
2. Set Authorization Type to "Bearer Token" or "API Key"
3. Add header: `Authorization: Token YOUR_TOKEN_HERE`
4. Test the endpoints listed above

---

## 📁 Project Structure

```
Meta-Backend-Lemon-Project/
├── LittleLemon/              # Main project directory
│   ├── __init__.py
│   ├── settings.py           # Django settings
│   ├── urls.py               # Main URL configuration
│   ├── wsgi.py
│   └── asgi.py
├── LittleLemonAPI/           # API application
│   ├── __init__.py
│   ├── models.py             # Database models
│   ├── serializers.py        # DRF serializers
│   ├── views.py              # API views
│   ├── urls.py               # API URL routing
│   ├── permissions.py        # Custom permissions
│   ├── admin.py              # Django admin configuration
│   └── apps.py
├── manage.py                 # Django management script
├── requirements.txt          # Python dependencies
└── README.md                 # This file
```

---

## 🗄️ Database Models

### Category
- `id` (Primary Key)
- `slug` (Unique)
- `title`

### MenuItem
- `id` (Primary Key)
- `title`
- `price` (Decimal)
- `featured` (Boolean)
- `category` (Foreign Key to Category)

### Cart
- `id` (Primary Key)
- `user` (Foreign Key to User)
- `menuitem` (Foreign Key to MenuItem)
- `quantity` (Integer)
- `unit_price` (Decimal, computed)
- `price` (Decimal, computed)

### Order
- `id` (Primary Key)
- `user` (Foreign Key to User)
- `delivery_crew` (Foreign Key to User, nullable)
- `status` (Boolean: 0=in progress, 1=delivered)
- `total` (Decimal)
- `date` (Date)

### OrderItem
- `id` (Primary Key)
- `order` (Foreign Key to Order)
- `menuitem` (Foreign Key to MenuItem)
- `quantity` (Integer)
- `unit_price` (Decimal)
- `price` (Decimal)

---

## 🐛 Error Responses

### 401 Unauthorized
```json
{
  "detail": "Authentication credentials were not provided."
}
```

### 403 Forbidden
```json
{
  "detail": "You do not have permission to perform this action."
}
```

### 404 Not Found
```json
{
  "detail": "Not found."
}
```

### 400 Bad Request
```json
{
  "field_name": ["Error message for this field."]
}
```

---

## 📝 Notes

- **Cart items are user-specific**: Users can only view and modify their own cart
- **Prices are calculated server-side**: Clients cannot manipulate prices
- **Order workflow**: Customer adds items to cart → Creates order → Manager assigns delivery crew → Crew delivers
- **Status field**: `0` = out for delivery, `1` = delivered
- **Pagination**: Default page size is 3 for menu items, can be changed with `?perpage=` parameter

---

## 🤝 Contributing

This project was created as part of the Meta Back-End Developer Professional Certificate capstone project.

---

## 📄 License

This project is for educational purposes.

---

## 📞 Support

For questions or issues, please refer to the specification documents:
- `question_1_roles_menu_delivery.md`
- `question_2_customer_workflow.md`

---

## ✅ Implementation Checklist

- [x] Token-based authentication (Djoser)
- [x] User registration and login
- [x] Role-based access control (Manager, Delivery Crew, Customer)
- [x] User group management endpoints
- [x] Category model and endpoints
- [x] Menu item CRUD with filtering, searching, sorting, and pagination
- [x] Shopping cart functionality
- [x] Order creation from cart
- [x] Order management with role-based permissions
- [x] Delivery crew assignment
- [x] Order status updates
- [x] Proper permission checks and security
- [x] Comprehensive API documentation

---

**Built with Django REST Framework** 🎉
