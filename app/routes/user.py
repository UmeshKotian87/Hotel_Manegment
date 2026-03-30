from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app.models.database import get_db
from datetime import datetime

bp = Blueprint('user', __name__, url_prefix='/user')

@bp.route('/dashboard')
@login_required
def dashboard():
    """User dashboard"""
    db = get_db()
    
    # Get user's bookings
    bookings = db.execute('''
        SELECT b.*, r.room_number, r.room_type, r.price
        FROM bookings b
        JOIN rooms r ON b.room_id = r.id
        WHERE b.user_id = ?
        ORDER BY b.created_at DESC
    ''', (current_user.id,)).fetchall()
    
    return render_template('user/dashboard.html', bookings=bookings)

@bp.route('/rooms')
@login_required
def browse_rooms():
    """Browse available rooms"""
    db = get_db()
    
    # Get filter parameters
    room_type = request.args.get('room_type', '')
    min_price = request.args.get('min_price', '')
    max_price = request.args.get('max_price', '')
    
    # Build query
    query = 'SELECT * FROM rooms WHERE status = "available"'
    params = []
    
    if room_type:
        query += ' AND room_type = ?'
        params.append(room_type)
    
    if min_price:
        query += ' AND price >= ?'
        params.append(float(min_price))
    
    if max_price:
        query += ' AND price <= ?'
        params.append(float(max_price))
    
    query += ' ORDER BY price'
    
    rooms = db.execute(query, params).fetchall()
    
    # Get distinct room types for filter
    room_types = db.execute('SELECT DISTINCT room_type FROM rooms ORDER BY room_type').fetchall()
    
    return render_template('user/rooms.html', rooms=rooms, room_types=room_types)

@bp.route('/rooms/<int:room_id>')
@login_required
def room_details(room_id):
    """View room details"""
    db = get_db()
    room = db.execute('SELECT * FROM rooms WHERE id = ?', (room_id,)).fetchone()
    
    if not room:
        flash('Room not found', 'error')
        return redirect(url_for('user.browse_rooms'))
    
    return render_template('user/room_details.html', room=room)

@bp.route('/book/<int:room_id>', methods=['GET', 'POST'])
@login_required
def book_room(room_id):
    """Book a room"""
    db = get_db()
    room = db.execute('SELECT * FROM rooms WHERE id = ?', (room_id,)).fetchone()
    
    if not room:
        flash('Room not found', 'error')
        return redirect(url_for('user.browse_rooms'))
    
    if room['status'] != 'available':
        flash('Room is not available for booking', 'error')
        return redirect(url_for('user.browse_rooms'))
    
    if request.method == 'POST':
        check_in_date = request.form.get('check_in_date')
        check_out_date = request.form.get('check_out_date')
        guests = request.form.get('guests')
        special_requests = request.form.get('special_requests')
        
        error = None
        
        # Validation
        if not check_in_date or not check_out_date or not guests:
            error = 'Check-in date, check-out date, and number of guests are required'
        else:
            try:
                check_in = datetime.strptime(check_in_date, '%Y-%m-%d')
                check_out = datetime.strptime(check_out_date, '%Y-%m-%d')
                
                if check_in < datetime.now():
                    error = 'Check-in date cannot be in the past'
                elif check_out <= check_in:
                    error = 'Check-out date must be after check-in date'
                elif int(guests) > room['capacity']:
                    error = f'Room capacity is {room["capacity"]} guests'
                elif int(guests) < 1:
                    error = 'Number of guests must be at least 1'
                else:
                    # Calculate total price
                    days = (check_out - check_in).days
                    total_price = days * room['price']
                    
                    # Create booking
                    db.execute(
                        '''INSERT INTO bookings (user_id, room_id, check_in_date, check_out_date, guests, total_price, special_requests)
                           VALUES (?, ?, ?, ?, ?, ?, ?)''',
                        (current_user.id, room_id, check_in_date, check_out_date, guests, total_price, special_requests)
                    )
                    db.commit()
                    
                    flash('Booking request submitted successfully! Waiting for admin confirmation.', 'success')
                    return redirect(url_for('user.dashboard'))
            except ValueError:
                error = 'Invalid date format'
        
        if error:
            flash(error, 'error')
    
    return render_template('user/book_room.html', room=room)

@bp.route('/bookings/<int:booking_id>/cancel', methods=['POST'])
@login_required
def cancel_booking(booking_id):
    """Cancel a booking"""
    db = get_db()
    
    booking = db.execute(
        'SELECT * FROM bookings WHERE id = ? AND user_id = ?',
        (booking_id, current_user.id)
    ).fetchone()
    
    if not booking:
        flash('Booking not found', 'error')
        return redirect(url_for('user.dashboard'))
    
    if booking['status'] in ['cancelled', 'completed']:
        flash('Cannot cancel this booking', 'error')
        return redirect(url_for('user.dashboard'))
    
    db.execute('UPDATE bookings SET status = "cancelled" WHERE id = ?', (booking_id,))
    db.execute('UPDATE rooms SET status = "available" WHERE id = ?', (booking['room_id'],))
    db.commit()
    
    flash('Booking cancelled successfully', 'success')
    return redirect(url_for('user.dashboard'))

@bp.route('/profile')
@login_required
def profile():
    """View user profile"""
    db = get_db()
    user_data = db.execute('SELECT * FROM users WHERE id = ?', (current_user.id,)).fetchone()
    return render_template('user/profile.html', user=user_data)

@bp.route('/profile/edit', methods=['GET', 'POST'])
@login_required
def edit_profile():
    """Edit user profile"""
    db = get_db()
    
    if request.method == 'POST':
        full_name = request.form.get('full_name')
        email = request.form.get('email')
        phone = request.form.get('phone')
        
        error = None
        
        if not full_name or not email:
            error = 'Full name and email are required'
        else:
            # Check if email is already used by another user
            existing_user = db.execute(
                'SELECT id FROM users WHERE email = ? AND id != ?',
                (email, current_user.id)
            ).fetchone()
            
            if existing_user:
                error = 'Email is already in use'
        
        if error is None:
            db.execute(
                'UPDATE users SET full_name = ?, email = ?, phone = ? WHERE id = ?',
                (full_name, email, phone, current_user.id)
            )
            db.commit()
            flash('Profile updated successfully!', 'success')
            return redirect(url_for('user.profile'))
        
        flash(error, 'error')
    
    user_data = db.execute('SELECT * FROM users WHERE id = ?', (current_user.id,)).fetchone()
    return render_template('user/edit_profile.html', user=user_data)

# Made with Bob
