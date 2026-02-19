# Smart House Rent Management System

A comprehensive Django-based web application for managing house rentals with user authentication, advertisement management, rent requests, and admin dashboard.

## Features

### 1. User Authentication (10 Marks)
- User registration with email verification
- Login/logout functionality
- User profile management
- User roles (admin, users)

### 2. Rent Advertisement (10 Marks)
- Users can create house rent advertisements
- Admin approval workflow for advertisements
- Only approved advertisements are visible to all users

### 3. Rent Requests (10 Marks)
- Users can send rent requests to advertisement owners
- Advertisers can accept only one request per advertisement
- Once accepted, no more requests can be sent for that advertisement

### 4. Filtering (10 Marks)
- Filter rent advertisements by category
- Filter by location, rent amount range
- Search functionality

### 5. Saving Favorites (10 Marks)
- Users can save favorite advertisements
- View and manage favorite properties

### 6. Reviews and Ratings (10 Marks)
- Users can rate and review advertisements
- Average rating display for each property

### 7. Admin Dashboard (10 Marks)
- Admin can delete any advertisement
- View statistics (total ads, pending, approved, rented)
- Manage advertisement approval/rejection

## Installation

1. Clone the repository
2. Navigate to the project directory: `cd smart_house_rent`
3. Install dependencies: `pip install -r requirements.txt`
4. Run migrations: `python manage.py migrate`
5. Create initial data: `python manage.py create_initial_data`
6. Create superuser: `python manage.py createsuperuser`
7. Start the development server: `python manage.py runserver`

## Default Admin Credentials

- Username: `admin`
- Password: `admin123`

## Project Structure

```
smart_house_rent/
├── rent_app/
│   ├── models.py          # Database models
│   ├── views.py           # View functions
│   ├── forms.py           # Form classes
│   ├── urls.py            # URL patterns
│   ├── admin.py           # Admin configuration
│   ├── templates/         # HTML templates
│   └── static/            # Static files (CSS, JS, images)
├── smart_house_rent/
│   ├── settings.py        # Django settings
│   ├── urls.py            # Main URL configuration
│   └── wsgi.py            # WSGI application
└── manage.py              # Django management script
```

## Models

- **User**: Custom user model with roles and email verification
- **Category**: Property categories (Apartment, House, Villa, etc.)
- **Advertisement**: House rent advertisements
- **RentRequest**: Rent requests from users to property owners
- **Favorite**: User's favorite advertisements
- **Rating**: User ratings and reviews for advertisements

## Usage

1. **For Users:**
   - Register an account with email verification
   - Browse and filter available properties
   - Send rent requests to property owners
   - Rate and review properties
   - Save favorite properties

2. **For Admins:**
   - Access admin dashboard at `/admin-dashboard/`
   - Approve/reject advertisements
   - View system statistics
   - Manage user accounts

3. **For Property Owners:**
   - Create new advertisements
   - Manage rent requests
   - View property statistics

## Testing

The application includes comprehensive functionality for all required features. To test:

1. Start the development server
2. Visit `http://127.0.0.1:8000/`
3. Register a new user account
4. Create advertisements (pending approval)
5. Use admin account to approve advertisements
6. Test all user interactions

## Technologies Used

- Django 6.0.1
- Python 3.x
- SQLite (default database)
- Bootstrap 5.3.0
- Font Awesome 6.4.0

## Email Configuration

The application is configured to use console backend for email during development. In production, configure proper email settings in `settings.py`.

## License

This project is open source and available under the MIT License.