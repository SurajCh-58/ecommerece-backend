
# E-commerce Backend

An e-commerce backend built with **Django REST Framework (DRF)**. The project is organized into five independent Django apps, each responsible for a specific part of the e-commerce workflow.

## Apps and Features

### 1. Account
Handles user authentication and authorization using **django-allauth Headless** with `JWTTokenStrategy`.

- User registration and authentication.
- Email OTP verification using Django's console email backend to prototype the verification workflow.
- Automatic profile creation when a user registers.
- JWT-based authentication.

### 2. Product
Manages the product catalog.

- Admin-only product and category management.
- Product and category APIs.
- Support for uploading multiple images for a single product.
- Admin can designate one product image as the featured image.

### 3. Cart
Handles user shopping carts.

- Automatically creates a cart for an authenticated user when they add their first product.
- Adds products to the cart through related cart items.
- Supports managing cart items and quantities.

### 4. Order
Manages the checkout and order creation process.

- Users can proceed to checkout after adding products to their cart.
- Requires users to complete their profile before checkout.
- Retrieves customer details directly from the user's profile.
- Saves customer and shipping details in the order record.

### 5. Payment
Demonstrates the payment workflow without integrating an external payment gateway.

- Users select a payment method and visit the payment completion endpoint.
- Simulates a successful payment.
- Updates the payment status to `COMPLETED`.
- Updates the associated order status to `CONFIRMED`.

**Note:** The payment functionality is currently a demonstration flow. No real payment gateway or transaction verification is implemented.

## Tech Stack

- Python
- Django
- Django REST Framework
- django-allauth Headless
- JWT Authentication
- Database: [Add your database]

## Admin Dashboard Preview
[Admin Dashboard](docs/Dashboard.png)
