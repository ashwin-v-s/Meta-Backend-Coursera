# Quick Start Guide - Little Lemon API

Get the API running in 5 minutes!

## 🚀 Fast Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Setup Database
```bash
python manage.py makemigrations
python manage.py migrate
```

### 3. Create User Groups
```bash
python setup_groups.py
```

### 4. Load Sample Data (Optional)
```bash
python load_sample_data.py
```

### 5. Create Admin User (Optional)
```bash
python manage.py createsuperuser
```

### 6. Run Server
```bash
python manage.py runserver
```

**🎉 API is now running at: http://127.0.0.1:8000**

---

## 🧪 Quick Test

### 1. Register a user
```bash
curl -X POST http://127.0.0.1:8000/api/users \
  -H "Content-Type: application/json" \
  -d "{\"username\":\"testuser\",\"email\":\"test@test.com\",\"password\":\"testpass123\"}"
```

### 2. Login and get token
```bash
curl -X POST http://127.0.0.1:8000/api/token/login/ \
  -H "Content-Type: application/json" \
  -d "{\"username\":\"testuser\",\"password\":\"testpass123\"}"
```

**Save the token from the response!**

### 3. View menu items
```bash
curl -X GET http://127.0.0.1:8000/api/menu-items \
  -H "Authorization: Token YOUR_TOKEN_HERE"
```

---

## 📚 Next Steps

- Check out the full API documentation in `README.md`
- Access the admin panel at: http://127.0.0.1:8000/admin/
- Read the specification files:
  - `question_1_roles_menu_delivery.md`
  - `question_2_customer_workflow.md`

---

## 🔑 Available Endpoints

| Endpoint | Description |
|----------|-------------|
| `/api/users` | User registration |
| `/api/token/login/` | Get authentication token |
| `/api/menu-items` | Browse menu |
| `/api/cart/menu-items` | Manage cart |
| `/api/orders` | Manage orders |
| `/api/categories` | View categories |

For complete endpoint documentation, see `README.md`.

---

## 💡 Tips

- Use Postman or Insomnia for easier API testing
- Always include the token in the `Authorization` header
- Check the console logs for helpful error messages
- Visit `/admin/` to manage data through Django admin

---

**Happy Coding! 🍋**
