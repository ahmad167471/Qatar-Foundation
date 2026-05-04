# Qatar Foundation Admin Portal - Backend Setup Guide

## Project Overview

This is a complete Flask backend for the Qatar Foundation Admin Portal. The backend supports:

1. **Authentication**: Sign Up, Login, Forgot Password, Password Reset
2. **Opportunity Management**: Create, Read, Update, Delete opportunities
3. **Session Management**: Remember Me functionality and session persistence
4. **Database**: SQLite with SQLAlchemy ORM

## Project Structure

```
qatar_foundation_admin/
├── app.py                    # Main Flask application
├── models.py                 # Database models (Admin, Opportunity, PasswordReset)
├── routes.py                 # API route handlers
├── config.py                 # Configuration for different environments
├── requirements.txt          # Python dependencies
├── static/                   # Frontend files (HTML, CSS, JS)
└── instance/                 # Database storage (created automatically)
```

## Installation & Setup

### Prerequisites

- Python 3.8 or higher
- Git

### Step 1: Clone the Repository

```bash
git clone https://github.com/ahmad167471/Qatar-Foundation.git
cd qatar_foundation_admin
```

### Step 2: Create a Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Run the Application

```bash
python app.py
```

The application will be available at `http://localhost:5000`

## API Endpoints

### Authentication

- **POST** `/api/signup` - Create a new admin account
  - Request: `{fullName, email, password, confirmPassword}`
  - Response: Admin object with message

- **POST** `/api/login` - Login admin
  - Request: `{email, password, rememberMe}`
  - Response: Admin object with message

- **POST** `/api/logout` - Logout admin
  - Response: Success message

- **POST** `/api/forgot-password` - Request password reset
  - Request: `{email}`
  - Response: Success message (always, for security)

- **POST** `/api/reset-password` - Reset password with token
  - Request: `{token, password, confirmPassword}`
  - Response: Success message

- **GET** `/api/me` - Get current logged-in admin
  - Response: Admin object

### Opportunity Management

- **GET** `/api/opportunities` - Get all opportunities for logged-in admin
  - Response: List of opportunities

- **POST** `/api/opportunities` - Create new opportunity
  - Request: `{name, duration, startDate, description, skills, category, futureOpportunities, maxApplicants}`
  - Response: Created opportunity object

- **GET** `/api/opportunities/<id>` - Get opportunity details
  - Response: Opportunity object

- **PUT** `/api/opportunities/<id>` - Update opportunity
  - Request: Updated fields
  - Response: Updated opportunity object

- **DELETE** `/api/opportunities/<id>` - Delete opportunity
  - Response: Success message

## Database Models

### Admin Model
```python
- id (Primary Key)
- full_name (String)
- email (Unique)
- password_hash (String - never store plain text)
- created_at (DateTime)
- updated_at (DateTime)
- opportunities (Relationship to Opportunity)
```

### Opportunity Model
```python
- id (Primary Key)
- admin_id (Foreign Key)
- name (String)
- duration (String)
- start_date (String)
- description (Text)
- skills (Text, comma-separated)
- category (String)
- future_opportunities (Text)
- max_applicants (Integer, optional)
- created_at (DateTime)
- updated_at (DateTime)
```

### PasswordReset Model
```python
- id (Primary Key)
- admin_id (Foreign Key)
- token (Unique String)
- expires_at (DateTime - 1 hour expiration)
- created_at (DateTime)
```

## Features Implemented

### Day 1 - Authentication

✅ **US-1.1 Admin Sign Up**
- Full name, email, password, confirm password validation
- Email uniqueness check
- Password hashing with werkzeug
- Account creation to database

✅ **US-1.2 Admin Login**
- Email and password validation
- Generic error message for security
- Session management
- "Remember Me" functionality for extended sessions

✅ **US-1.3 Forgot Password**
- Email verification (always returns success for privacy)
- Token generation with 1-hour expiration
- Token validation and password reset

### Day 2 - Opportunity Management

✅ **US-2.1 View All Opportunities**
- Load only logged-in admin's opportunities
- Return empty state message if none exist

✅ **US-2.2 Add New Opportunity**
- Form validation (all required fields)
- Category validation
- Save to database linked to admin
- Instant UI update without page refresh

✅ **US-2.3 Opportunities Persist After Login**
- Database storage ensures data persists
- Admin isolation - can only see own opportunities

✅ **US-2.4 View Opportunity Details**
- Fetch specific opportunity details
- Security check - only own opportunities

✅ **US-2.5 Edit Opportunity**
- Form validation
- Update database record
- Instant UI update

✅ **US-2.6 Delete Opportunity**
- Confirmation dialog
- Remove from database
- Instant UI update

## Frontend Integration

The frontend (`static/admin.js`) makes fetch requests to these API endpoints:

```javascript
// Authentication
POST /api/signup
POST /api/login
POST /api/logout
POST /api/forgot-password
GET /api/me

// Opportunities
GET /api/opportunities
POST /api/opportunities
GET /api/opportunities/{id}
PUT /api/opportunities/{id}
DELETE /api/opportunities/{id}
```

## Testing

### Test Sign Up
```bash
curl -X POST http://localhost:5000/api/signup \
  -H "Content-Type: application/json" \
  -d '{
    "fullName": "John Doe",
    "email": "john@example.com",
    "password": "password123",
    "confirmPassword": "password123"
  }'
```

### Test Login
```bash
curl -X POST http://localhost:5000/api/login \
  -H "Content-Type: application/json" \
  -c cookies.txt \
  -d '{
    "email": "john@example.com",
    "password": "password123",
    "rememberMe": true
  }'
```

### Test Create Opportunity
```bash
curl -X POST http://localhost:5000/api/opportunities \
  -H "Content-Type: application/json" \
  -b cookies.txt \
  -d '{
    "name": "Full Stack Development",
    "duration": "3 months",
    "startDate": "2024-06-01",
    "description": "Learn full stack web development",
    "skills": "JavaScript,React,Node.js",
    "category": "Technology",
    "futureOpportunities": "Senior Developer roles",
    "maxApplicants": 50
  }'
```

## Configuration

Edit `config.py` to change:
- Database URI
- Session settings
- Secret key (change in production)
- Debug mode

### Environment Variables

- `FLASK_ENV`: Set to 'development' or 'production'
- `SECRET_KEY`: Use a strong secret in production

## Security Notes

1. **Password Hashing**: Passwords are hashed using werkzeug's `generate_password_hash` and verified with `check_password_hash`
2. **Session Security**: Sessions are httponly and samesite cookies
3. **Data Isolation**: Admins can only access their own opportunities
4. **Error Messages**: Generic error messages prevent information leakage
5. **Email Privacy**: Forgot password always returns success to prevent email enumeration

## Production Deployment

Before deploying to production:

1. Change `SECRET_KEY` to a strong random value
2. Set `DEBUG = False` in config
3. Use PostgreSQL instead of SQLite
4. Set `SESSION_COOKIE_SECURE = True`
5. Use HTTPS
6. Set up email sending for password reset
7. Configure CORS properly

## Troubleshooting

### Database Issues
```bash
# Remove database and recreate
rm -rf instance/
python app.py
```

### Module Import Errors
```bash
# Reinstall dependencies
pip install --upgrade -r requirements.txt
```

### Port Already in Use
```bash
# Change port in app.py
app.run(port=5001)
```

## Support & Documentation

For more information about the user stories, see the `FRONTEND_UPDATE_REQUIRED.md` file included in the project.

## License

This project is for the Qatar Foundation Internship Program.
