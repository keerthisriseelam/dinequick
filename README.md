# 🍽️ DineQuick - Smart Restaurant Ordering & Management System

DineQuick is a web-based Restaurant Management System developed using **Python, Flask, SQLite, HTML, CSS, and JavaScript**. The application streamlines restaurant operations by enabling digital table ordering, automated billing, menu management, kitchen workflow tracking, and role-based administration through a centralized platform.

---

## 🎯 Project Overview

DineQuick is designed to simplify restaurant operations by replacing traditional manual ordering processes with a digital solution. Customers can browse menus, place orders from their assigned table, track order progress, and receive automated billing, while administrators and kitchen staff efficiently manage restaurant activities through dedicated dashboards.

---

## 🚀 CORE FEATURES

### 🔐 Role-Based Authentication System

* Secure Login and Logout functionality
* Password hashing using Werkzeug Security
* Session-based authentication
* Role-based access control
* Separate dashboards for:

  * Admin
  * Staff/Kitchen
  * Customer/User

### 👥 User Management

* Add new users
* Update user information
* Delete users
* Manage user roles
* User profile management
* Password update functionality

### 🍔 Dynamic Menu Management

* Category-based menu organization
* Food categories:

  * Starters
  * Main Course
  * Drinks
* Add new menu items
* Update menu prices
* Food availability management
* Dynamic menu rendering from SQLite database

### 🍽️ Table-Based Ordering System

* Dedicated ordering sessions for restaurant tables
* Automatic table identification
* Table-specific order management
* Seamless digital ordering experience

### 🛒 Smart Cart Management

* Add food items to cart
* Increase or decrease item quantities
* Remove items automatically when quantity reaches zero
* Session-based cart persistence
* Real-time cart updates using AJAX APIs

### 💰 Automated Billing System

* Automatic subtotal calculation
* CGST calculation
* SGST calculation
* Service charge calculation
* Dynamic bill generation
* Real-time total amount computation

### 📦 Order Management System

* Place customer orders digitally
* Store order history in database
* Track ordered items
* View order details
* Monitor order status progression

### 👨‍🍳 Kitchen Dashboard

* Live order monitoring
* Active order tracking
* Order workflow management
* Status transitions:

  * Placed
  * Cooking
  * Ready
  * Served
* Historical order records

### 📊 Admin Dashboard

* User statistics monitoring
* Daily revenue calculation
* Active table tracking
* Recent order monitoring
* Restaurant performance overview

### ⚙️ Restaurant Configuration Management

* Update CGST percentage
* Update SGST percentage
* Update service charge percentage
* Dynamic restaurant billing customization

---

## 🛠️ TECHNOLOGY STACK

| Technology        | Purpose                |
| ----------------- | ---------------------- |
| Python            | Backend Development    |
| Flask             | Web Framework          |
| SQLite            | Database Management    |
| HTML5             | Frontend Development   |
| CSS3              | User Interface Styling |
| JavaScript        | Dynamic Interactions   |
| AJAX              | Real-Time Cart Updates |
| Werkzeug Security | Password Hashing       |

---

## 📂 DATABASE MODULES

### Users Table

Stores:

* Username
* Email
* Password (Hashed)
* User Role

### Menu Items Table

Stores:

* Item Name
* Price
* Category
* Description
* Availability Status

### Orders Table

Stores:

* Table Number
* Order Status
* Tax Information
* Total Bill Amount
* Order Timestamp

### Order Items Table

Stores:

* Order Reference
* Food Item Details
* Quantity
* Price

### Configurations Table

Stores:

* CGST Percentage
* SGST Percentage
* Service Charge Percentage

---

## 🌐 APPLICATION ROUTES

### 🔐 Authentication

| Route     | Method   | Description         |
| --------- | -------- | ------------------- |
| `/`       | GET/POST | Login Page          |
| `/login`  | GET/POST | User Authentication |
| `/logout` | GET      | Logout User         |

### 👤 User Dashboard

| Route        | Method   | Description            |
| ------------ | -------- | ---------------------- |
| `/dashboard` | GET/POST | User Profile Dashboard |

### 🍽️ Menu & Ordering

| Route                | Method | Description            |
| -------------------- | ------ | ---------------------- |
| `/menu`              | GET    | Browse Restaurant Menu |
| `/cart`              | GET    | View Cart              |
| `/order/place`       | POST   | Place Order            |
| `/order/status/<id>` | GET    | Track Order Status     |

### 🛒 Cart APIs

| Route              | Method | Description             |
| ------------------ | ------ | ----------------------- |
| `/api/cart/update` | POST   | Update Cart Dynamically |

### 🍽️ Table Management

| Route               | Method | Description                  |
| ------------------- | ------ | ---------------------------- |
| `/table/<table_id>` | GET    | Table-Based Ordering Session |

### 👨‍🍳 Kitchen Operations

| Route                               | Method | Description         |
| ----------------------------------- | ------ | ------------------- |
| `/kitchen`                          | GET    | Kitchen Dashboard   |
| `/kitchen/transition/<id>/<status>` | GET    | Update Order Status |

### 🔑 Admin Operations

| Route                      | Method | Description                 |
| -------------------------- | ------ | --------------------------- |
| `/admin/dashboard`         | GET    | Admin Dashboard             |
| `/admin/panel`             | GET    | Restaurant Management Panel |
| `/admin/users/add`         | POST   | Add User                    |
| `/admin/users/update/<id>` | POST   | Update User                 |
| `/admin/users/delete/<id>` | POST   | Delete User                 |
| `/admin/menu/add`          | POST   | Add Menu Item               |
| `/admin/menu/update/<id>`  | POST   | Update Menu Item            |
| `/admin/config/update`     | POST   | Update Tax Configuration    |
| `/admin/qr-display`        | GET    | Active Table Monitoring     |

---

## ⚙️ INSTALLATION & LOCAL DEPLOYMENT

### Clone Repository

```bash
git clone https://github.com/keerthisriseelam/dinequick.git
cd dinequick
```

### Install Dependencies

```bash
pip install flask werkzeug
```

### Run the Application

```bash
python app.py
```

### Open in Browser

```text
http://127.0.0.1:5000
```

---

## 🔑 DEFAULT LOGIN CREDENTIALS

### Admin Account

```text
Username: admin
Password: admin123
```

### User Account

```text
Username: user
Password: user123
```

---

## 📊 SYSTEM WORKFLOW

1. User logs into the system.
2. Customer enters a table session.
3. Customer browses the restaurant menu.
4. Items are added to the cart.
5. System calculates taxes and total bill automatically.
6. Customer places the order.
7. Kitchen staff receives live order updates.
8. Staff updates order status.
9. Customer tracks order progress.
10. Admin monitors restaurant operations and revenue.
## 🎥 Project Demo Video

[Click Here to Watch the Demo](https://drive.google.com/file/d/1JceUz6J6IoHJni2NV8_jmR6u4f1sLemE/view?usp=sharing)
