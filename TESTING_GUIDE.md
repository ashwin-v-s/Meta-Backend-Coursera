# API Testing Guide

Complete testing checklist to verify all functionality works.

## 🚀 Prerequisites

```bash
# Start the server
python manage.py runserver
```

Base URL: `http://127.0.0.1:8000/api/`

---

## ✅ Test Checklist

### 1. Authentication Tests

#### ✓ User Registration
```bash
curl -X POST http://127.0.0.1:8000/api/users \
  -H "Content-Type: application/json" \
  -d '{"username":"testcustomer","email":"customer@test.com","password":"pass123456"}'
```
**Expected:** 201 Created with user details

#### ✓ User Login
```bash
curl -X POST http://127.0.0.1:8000/api/token/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"testcustomer","password":"pass123456"}'
```
**Expected:** 200 OK with auth_token  
**Save this token as `CUSTOMER_TOKEN`**

#### ✓ Invalid Login
```bash
curl -X POST http://127.0.0.1:8000/api/token/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"testcustomer","password":"wrongpassword"}'
```
**Expected:** 400 Bad Request

---

### 2. Menu Tests (Customer)

#### ✓ View Menu (Authenticated)
```bash
curl -X GET http://127.0.0.1:8000/api/menu-items \
  -H "Authorization: Token CUSTOMER_TOKEN"
```
**Expected:** 200 OK with paginated menu items

#### ✓ View Menu (No Auth)
```bash
curl -X GET http://127.0.0.1:8000/api/menu-items
```
**Expected:** 401 Unauthorized

#### ✓ Single Menu Item
```bash
curl -X GET http://127.0.0.1:8000/api/menu-items/1 \
  -H "Authorization: Token CUSTOMER_TOKEN"
```
**Expected:** 200 OK with item details

#### ✓ Filter by Category
```bash
curl -X GET "http://127.0.0.1:8000/api/menu-items?category__title=Starters" \
  -H "Authorization: Token CUSTOMER_TOKEN"
```
**Expected:** 200 OK with only starters

#### ✓ Search Items
```bash
curl -X GET "http://127.0.0.1:8000/api/menu-items?search=pasta" \
  -H "Authorization: Token CUSTOMER_TOKEN"
```
**Expected:** 200 OK with matching items

#### ✓ Sort by Price
```bash
curl -X GET "http://127.0.0.1:8000/api/menu-items?ordering=price" \
  -H "Authorization: Token CUSTOMER_TOKEN"
```
**Expected:** 200 OK with items sorted by price (low to high)

#### ✓ Customer Cannot Create Menu Item
```bash
curl -X POST http://127.0.0.1:8000/api/menu-items \
  -H "Authorization: Token CUSTOMER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title":"New Item","price":"10.00","category_id":1}'
```
**Expected:** 403 Forbidden

---

### 3. Cart Tests

#### ✓ View Empty Cart
```bash
curl -X GET http://127.0.0.1:8000/api/cart/menu-items \
  -H "Authorization: Token CUSTOMER_TOKEN"
```
**Expected:** 200 OK with empty array

#### ✓ Add Item to Cart
```bash
curl -X POST http://127.0.0.1:8000/api/cart/menu-items \
  -H "Authorization: Token CUSTOMER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"menuitem_id":1,"quantity":2}'
```
**Expected:** 201 Created with cart item

#### ✓ View Cart with Items
```bash
curl -X GET http://127.0.0.1:8000/api/cart/menu-items \
  -H "Authorization: Token CUSTOMER_TOKEN"
```
**Expected:** 200 OK with cart items and computed prices

#### ✓ Add Another Item
```bash
curl -X POST http://127.0.0.1:8000/api/cart/menu-items \
  -H "Authorization: Token CUSTOMER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"menuitem_id":3,"quantity":1}'
```
**Expected:** 201 Created

#### ✓ Try to Add Duplicate Item
```bash
curl -X POST http://127.0.0.1:8000/api/cart/menu-items \
  -H "Authorization: Token CUSTOMER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"menuitem_id":1,"quantity":1}'
```
**Expected:** 400 Bad Request (item already in cart)

---

### 4. Order Tests

#### ✓ View Orders (Initially Empty)
```bash
curl -X GET http://127.0.0.1:8000/api/orders \
  -H "Authorization: Token CUSTOMER_TOKEN"
```
**Expected:** 200 OK with empty array

#### ✓ Create Order from Empty Cart
```bash
# First clear cart
curl -X DELETE http://127.0.0.1:8000/api/cart/menu-items \
  -H "Authorization: Token CUSTOMER_TOKEN"

# Try to create order
curl -X POST http://127.0.0.1:8000/api/orders \
  -H "Authorization: Token CUSTOMER_TOKEN"
```
**Expected:** 400 Bad Request (cart is empty)

#### ✓ Add Items and Create Order
```bash
# Add items to cart
curl -X POST http://127.0.0.1:8000/api/cart/menu-items \
  -H "Authorization: Token CUSTOMER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"menuitem_id":1,"quantity":2}'

curl -X POST http://127.0.0.1:8000/api/cart/menu-items \
  -H "Authorization: Token CUSTOMER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"menuitem_id":3,"quantity":1}'

# Create order
curl -X POST http://127.0.0.1:8000/api/orders \
  -H "Authorization: Token CUSTOMER_TOKEN"
```
**Expected:** 201 Created with order details and order_items

#### ✓ Verify Cart is Cleared
```bash
curl -X GET http://127.0.0.1:8000/api/cart/menu-items \
  -H "Authorization: Token CUSTOMER_TOKEN"
```
**Expected:** 200 OK with empty array

#### ✓ View Order History
```bash
curl -X GET http://127.0.0.1:8000/api/orders \
  -H "Authorization: Token CUSTOMER_TOKEN"
```
**Expected:** 200 OK with created order

#### ✓ View Single Order
```bash
curl -X GET http://127.0.0.1:8000/api/orders/1 \
  -H "Authorization: Token CUSTOMER_TOKEN"
```
**Expected:** 200 OK with order details

#### ✓ Customer Cannot Modify Order
```bash
curl -X PATCH http://127.0.0.1:8000/api/orders/1 \
  -H "Authorization: Token CUSTOMER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"status":1}'
```
**Expected:** 403 Forbidden

---

### 5. Manager Tests

#### ✓ Create Manager User
```bash
# First create a user
curl -X POST http://127.0.0.1:8000/api/users \
  -H "Content-Type: application/json" \
  -d '{"username":"manager1","email":"manager@test.com","password":"manager123"}'

# Login as manager
curl -X POST http://127.0.0.1:8000/api/token/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"manager1","password":"manager123"}'
```
**Save as `MANAGER_TOKEN`**

**Note:** Manager user needs to be added to Manager group via admin or by existing manager

#### ✓ Create Menu Item (Manager)
```bash
curl -X POST http://127.0.0.1:8000/api/menu-items \
  -H "Authorization: Token MANAGER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title":"New Special","price":"19.99","featured":true,"category_id":2}'
```
**Expected:** 201 Created

#### ✓ Update Menu Item
```bash
curl -X PATCH http://127.0.0.1:8000/api/menu-items/1 \
  -H "Authorization: Token MANAGER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"featured":true}'
```
**Expected:** 200 OK

#### ✓ View All Orders (Manager)
```bash
curl -X GET http://127.0.0.1:8000/api/orders \
  -H "Authorization: Token MANAGER_TOKEN"
```
**Expected:** 200 OK with all orders (not filtered by user)

#### ✓ Assign Delivery Crew
```bash
curl -X PATCH http://127.0.0.1:8000/api/orders/1 \
  -H "Authorization: Token MANAGER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"delivery_crew":3}'
```
**Expected:** 200 OK (user 3 must be in Delivery Crew group)

#### ✓ Update Order Status
```bash
curl -X PATCH http://127.0.0.1:8000/api/orders/1 \
  -H "Authorization: Token MANAGER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"status":1}'
```
**Expected:** 200 OK

---

### 6. Category Tests

#### ✓ View Categories
```bash
curl -X GET http://127.0.0.1:8000/api/categories \
  -H "Authorization: Token CUSTOMER_TOKEN"
```
**Expected:** 200 OK with all categories

---

### 7. Pagination Tests

#### ✓ First Page
```bash
curl -X GET "http://127.0.0.1:8000/api/menu-items?page=1" \
  -H "Authorization: Token CUSTOMER_TOKEN"
```
**Expected:** 200 OK with first 3 items and pagination links

#### ✓ Custom Page Size
```bash
curl -X GET "http://127.0.0.1:8000/api/menu-items?perpage=5" \
  -H "Authorization: Token CUSTOMER_TOKEN"
```
**Expected:** 200 OK with 5 items per page

---

## 📊 Expected Results Summary

| Test Category | Total Tests | Should Pass |
|--------------|-------------|-------------|
| Authentication | 3 | ✓ All |
| Menu (Customer) | 8 | ✓ All |
| Cart | 6 | ✓ All |
| Orders (Customer) | 8 | ✓ All |
| Manager Operations | 7 | ✓ All |
| Categories | 1 | ✓ All |
| Pagination | 2 | ✓ All |
| **TOTAL** | **35** | **35** |

---

## 🛠️ Testing with Postman

1. Import environment variables:
   - `BASE_URL`: `http://127.0.0.1:8000/api`
   - `CUSTOMER_TOKEN`: (from login)
   - `MANAGER_TOKEN`: (from login)

2. Create collection with all endpoints

3. Set Authorization header:
   - Type: API Key
   - Key: `Authorization`
   - Value: `Token {{CUSTOMER_TOKEN}}`

---

## ✅ All Tests Pass?

If all tests return expected results, your API is working correctly! 🎉

---

## 🐛 Troubleshooting

**401 Unauthorized:**
- Check token is correct
- Include "Authorization: Token YOUR_TOKEN" header

**403 Forbidden:**
- User doesn't have permission
- Check user role/group membership

**404 Not Found:**
- Resource doesn't exist
- Check ID in URL

**400 Bad Request:**
- Invalid data
- Check request body
- Read error message for details

---

**Happy Testing! 🧪**
