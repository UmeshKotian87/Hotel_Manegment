# Online Hotel Management System

A full-stack Python web application for managing hotel operations with separate admin and user interfaces.

## Features

### Admin Features
- **Dashboard**: View statistics (total rooms, bookings, users, available rooms)
- **Room Management**: Full CRUD operations for hotel rooms
  - Add new rooms with details (type, price, capacity, amenities)
  - Edit existing room information
  - Delete rooms (with validation for active bookings)
  - View all rooms with status
- **Booking Management**: 
  - View all bookings
  - Update booking status (pending, confirmed, cancelled, completed)
  - Delete bookings
- **User Management**:
  - View all registered users
  - Delete users (with validation for active bookings)

### User Features
- **User Registration & Login**: Secure authentication system
- **Browse Rooms**: 
  - View available rooms
  - Filter by room type and price range
  - View detailed room information
- **Book Rooms**:
  - Select check-in and check-out dates
  - Specify number of guests
  - Add special requests
- **My Bookings**: View and manage personal bookings
- **Profile Management**: Update personal information

## Technology Stack

- **Backend**: Python Flask
- **Database**: SQLite
- **Authentication**: Flask-Login
- **Frontend**: HTML, CSS, JavaScript
- **Password Security**: Werkzeug password hashing

## Project Structure

```
Online_Hotel_Management_System/
├── app/
│   ├── __init__.py              # Flask app initialization
│   ├── models/
│   │   ├── database.py          # Database setup and queries
│   │   └── user.py              # User model
│   ├── routes/
│   │   ├── auth.py              # Authentication routes
│   │   ├── admin.py             # Admin routes
│   │   └── user.py              # User routes
│   ├── templates/
│   │   ├── base.html            # Base template
│   │   ├── login.html           # Login page
│   │   ├── register.html        # Registration page
│   │   ├── admin/               # Admin templates
│   │   │   ├── dashboard.html
│   │   │   ├── rooms.html
│   │   │   ├── add_room.html
│   │   │   ├── edit_room.html
│   │   │   ├── bookings.html
│   │   │   └── users.html
│   │   └── user/                # User templates
│   │       ├── dashboard.html
│   │       ├── rooms.html
│   │       ├── room_details.html
│   │       ├── book_room.html
│   │       ├── profile.html
│   │       └── edit_profile.html
│   └── static/
│       ├── css/
│       │   └── style.css        # Styling
│       └── js/
│           └── main.js          # JavaScript functionality
├── run.py                       # Application entry point
├── requirements.txt             # Python dependencies
└── README.md                    # This file
```

## Installation

1. **Clone or download the project**

2. **Create a virtual environment** (recommended):
   ```bash
   python -m venv venv
   
   # On macOS/Linux:
   source venv/bin/activate
   
   # On Windows:
   venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Running the Application

1. **Start the Flask server**:
   ```bash
   python run.py
   ```

2. **Access the application**:
   - Open your browser and go to: `http://localhost:5000`

3. **Default Admin Credentials**:
   - Username: `admin`
   - Password: `admin123`

## Database Schema

### Users Table
- id (Primary Key)
- username (Unique)
- password (Hashed)
- email (Unique)
- full_name
- phone
- role (admin/user)
- created_at

### Rooms Table
- id (Primary Key)
- room_number (Unique)
- room_type
- price
- capacity
- description
- amenities
- status (available/occupied/maintenance)
- image_url
- created_at

### Bookings Table
- id (Primary Key)
- user_id (Foreign Key)
- room_id (Foreign Key)
- check_in_date
- check_out_date
- guests
- total_price
- status (pending/confirmed/cancelled/completed)
- special_requests
- created_at

## Usage Guide

### For Admin:

1. **Login** with admin credentials
2. **Dashboard**: View overall statistics
3. **Manage Rooms**:
   - Click "Rooms" in navigation
   - Add new rooms using "Add New Room" button
   - Edit or delete existing rooms
4. **Manage Bookings**:
   - Click "Bookings" in navigation
   - Update booking status using dropdown
   - Delete bookings if needed
5. **Manage Users**:
   - Click "Users" in navigation
   - View all registered users
   - Delete users if necessary

### For Users:

1. **Register** a new account
2. **Login** with your credentials
3. **Browse Rooms**:
   - Click "Browse Rooms" in navigation
   - Use filters to find suitable rooms
   - Click "View Details" for more information
4. **Book a Room**:
   - Click "Book Now" on desired room
   - Fill in booking details
   - Submit booking request
5. **Manage Bookings**:
   - View your bookings in "Dashboard"
   - Cancel bookings if needed
6. **Update Profile**:
   - Click "Profile" in navigation
   - Edit your information

## Security Features

- Password hashing using Werkzeug
- Session-based authentication with Flask-Login
- Role-based access control (Admin/User)
- CSRF protection
- Input validation
- SQL injection prevention through parameterized queries

## Future Enhancements

- Payment gateway integration
- Email notifications
- Room availability calendar
- Advanced search and filtering
- Reviews and ratings system
- Multi-language support
- Mobile responsive design improvements
- Image upload for rooms
- Booking history and analytics
- Export data to PDF/Excel

## Troubleshooting

### Database Issues
- If you encounter database errors, delete `hotel_management.db` and restart the application. The database will be recreated automatically.

### Port Already in Use
- If port 5000 is already in use, modify the port in `run.py`:
  ```python
  app.run(debug=True, host='0.0.0.0', port=5001)
  ```

### Module Not Found Errors
- Ensure all dependencies are installed:
  ```bash
  pip install -r requirements.txt
  ```

## Contributing

Feel free to fork this project and submit pull requests for any improvements.

## License

This project is open-source and available for educational purposes.

## Contact

For questions or support, please create an issue in the project repository.

---

**Note**: This is a demonstration project. For production use, additional security measures, error handling, and testing should be implemented."# Hotel_Manegment" 
