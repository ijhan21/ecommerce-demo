# E-Commerce Shopping Mall

Full-stack e-commerce application built with Django REST Framework and React.

## Tech Stack

### Backend
- Python 3.12
- Django 5.1
- Django REST Framework
- PostgreSQL
- JWT Authentication
- Gunicorn

### Frontend
- React 19.1.1
- Vite 7.2.2
- Tailwind CSS 3
- React Router DOM v7
- Zustand (State Management)
- Axios

## Features

- User authentication (Register, Login, JWT)
- Product browsing with search and filtering
- Shopping cart management
- Order placement and tracking
- Responsive design

## Prerequisites

- Docker and Docker Compose
- Node.js 20+ (for local development)
- Python 3.12+ (for local development)

## Quick Start with Docker

1. Clone the repository:
```bash
git clone <repository-url>
cd ecomerce-demo
```

2. Create environment file:
```bash
cp .env.example .env
# Edit .env and set your own SECRET_KEY and passwords
```

3. Build and run with Docker Compose:
```bash
docker-compose up --build
```

4. Access the application:
- Frontend: http://localhost
- Backend API: http://localhost:8000/api
- Admin: http://localhost:8000/admin

## Local Development

### Backend Setup

1. Navigate to backend directory:
```bash
cd be
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create .env file:
```bash
cp .env.example .env
# Edit .env with your settings
```

5. Run migrations:
```bash
python manage.py migrate
```

6. Create superuser:
```bash
python manage.py createsuperuser
```

7. Run development server:
```bash
python manage.py runserver
```

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd fe
```

2. Install dependencies:
```bash
npm install
```

3. Create .env file:
```bash
cp .env.example .env.development
# Edit .env.development if needed
```

4. Run development server:
```bash
npm run dev
```

5. Access the application at http://localhost:5173

## API Documentation

### Authentication Endpoints
- `POST /api/users/auth/register/` - User registration
- `POST /api/users/auth/login/` - User login
- `POST /api/users/auth/refresh/` - Refresh access token
- `POST /api/users/auth/logout/` - Logout (blacklist refresh token)
- `GET /api/users/auth/me/` - Get current user

### Product Endpoints
- `GET /api/products/` - List products (with search & filters)
- `GET /api/products/{slug}/` - Get product detail
- `GET /api/products/categories/` - List categories

### Cart Endpoints
- `GET /api/cart/` - Get user's cart
- `POST /api/cart/items/` - Add item to cart
- `PATCH /api/cart/items/{id}/` - Update cart item quantity
- `DELETE /api/cart/items/{id}/` - Remove item from cart
- `DELETE /api/cart/clear/` - Clear entire cart

### Order Endpoints
- `GET /api/orders/` - List user's orders
- `GET /api/orders/{order_number}/` - Get order detail
- `POST /api/orders/create-from-cart/` - Create order from cart
- `POST /api/orders/{order_number}/pay/` - Pay for order (virtual)
- `POST /api/orders/{order_number}/cancel/` - Cancel order

## Project Structure

```
ecomerce-demo/
├── be/                     # Backend (Django)
│   ├── config/            # Project settings
│   ├── users/             # User authentication app
│   ├── products/          # Product catalog app
│   ├── cart/              # Shopping cart app
│   ├── orders/            # Order management app
│   ├── manage.py
│   ├── requirements.txt
│   └── Dockerfile
├── fe/                     # Frontend (React)
│   ├── src/
│   │   ├── api/           # API client modules
│   │   ├── components/    # Reusable components
│   │   ├── pages/         # Page components
│   │   ├── store/         # Zustand stores
│   │   ├── utils/         # Utility functions
│   │   └── App.jsx
│   ├── public/
│   ├── package.json
│   ├── vite.config.js
│   ├── nginx.conf
│   └── Dockerfile
├── docker-compose.yml
└── README.md
```

## Environment Variables

### Backend (.env)
```
SECRET_KEY=your-secret-key
DEBUG=False
DATABASE_URL=postgresql://user:password@localhost:5432/dbname
ALLOWED_HOSTS=localhost,127.0.0.1
CORS_ALLOWED_ORIGINS=http://localhost:80
```

### Frontend (.env.development / .env.production)
```
VITE_API_BASE_URL=http://localhost:8000/api
VITE_APP_NAME=E-Commerce Shop
```

## Testing

### Backend Tests
```bash
cd be
python manage.py test
```

### Frontend Tests
```bash
cd fe
npm run test
```

## Building for Production

### Backend
```bash
cd be
docker build -t ecommerce-backend .
```

### Frontend
```bash
cd fe
docker build -t ecommerce-frontend .
```

### Full Stack
```bash
docker-compose -f docker-compose.yml up --build -d
```

## License

MIT License

## Contributing

Pull requests are welcome. For major changes, please open an issue first to discuss what you would like to change.