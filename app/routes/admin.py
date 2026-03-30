from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from functools import wraps
from app.models.database import get_db
from datetime import datetime

bp = Blueprint('admin', __name__, url_prefix='/admin')

def admin_required(f):
    """Decorator to require admin role"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash('Access denied. Admin privileges required.', 'error')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

@bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    """Admin dashboard"""
    db = get_db()
    
    # Get statistics
    total_rooms = db.execute('SELECT COUNT(*) as count FROM rooms').fetchone()['count']
    total_bookings = db.execute('SELECT COUNT(*) as count FROM bookings').fetchone()['count']
    total_users = db.execute('SELECT COUNT(*) as count FROM users WHERE role = "user"').fetchone()['count']
    available_rooms = db.execute('SELECT COUNT(*) as count FROM rooms WHERE status = "available"').fetchone()['count']
    
    # Get recent bookings
    recent_bookings = db.execute('''
        SELECT b.*, u.full_name, u.email, r.room_number, r.room_type
        FROM bookings b
        JOIN users u ON b.user_id = u.id
        JOIN rooms r ON b.room_id = r.id
        ORDER BY b.created_at DESC
        LIMIT 10
    ''').fetchall()
    
    return render_template('admin/dashboard.html',
                         total_rooms=total_rooms,
                         total_bookings=total_bookings,
                         total_users=total_users,
                         available_rooms=available_rooms,
                         recent_bookings=recent_bookings)

# ============= ROOM MANAGEMENT =============

@bp.route('/rooms')
@login_required
@admin_required
def rooms():
    """List all rooms"""
    db = get_db()
    rooms = db.execute('SELECT * FROM rooms ORDER BY room_number').fetchall()
    return render_template('admin/rooms.html', rooms=rooms)

@bp.route('/rooms/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add_room():
    """Add new room"""
    if request.method == 'POST':
        room_number = request.form.get('room_number')
        room_type = request.form.get('room_type')
        price = request.form.get('price')
        capacity = request.form.get('capacity')
        description = request.form.get('description')
        amenities = request.form.get('amenities')
        status = request.form.get('status', 'available')
        image_url = request.form.get('image_url')
        
        db = get_db()
        error = None
        
        if not room_number or not room_type or not price or not capacity:
            error = 'Room number, type, price, and capacity are required'
        elif db.execute('SELECT id FROM rooms WHERE room_number = ?', (room_number,)).fetchone():
            error = f'Room {room_number} already exists'
        
        if error is None:
            db.execute(
                '''INSERT INTO rooms (room_number, room_type, price, capacity, description, amenities, status, image_url)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                (room_number, room_type, price, capacity, description, amenities, status, image_url)
            )
            db.commit()
            flash('Room added successfully!', 'success')
            return redirect(url_for('admin.rooms'))
        
        flash(error, 'error')
    
    return render_template('admin/add_room.html')

@bp.route('/rooms/edit/<int:room_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_room(room_id):
    """Edit room details"""
    db = get_db()
    room = db.execute('SELECT * FROM rooms WHERE id = ?', (room_id,)).fetchone()
    
    if not room:
        flash('Room not found', 'error')
        return redirect(url_for('admin.rooms'))
    
    if request.method == 'POST':
        room_number = request.form.get('room_number')
        room_type = request.form.get('room_type')
        price = request.form.get('price')
        capacity = request.form.get('capacity')
        description = request.form.get('description')
        amenities = request.form.get('amenities')
        status = request.form.get('status')
        image_url = request.form.get('image_url')
        
        db.execute(
            '''UPDATE rooms 
               SET room_number = ?, room_type = ?, price = ?, capacity = ?, 
                   description = ?, amenities = ?, status = ?, image_url = ?
               WHERE id = ?''',
            (room_number, room_type, price, capacity, description, amenities, status, image_url, room_id)
        )
        db.commit()
        flash('Room updated successfully!', 'success')
        return redirect(url_for('admin.rooms'))
    
    return render_template('admin/edit_room.html', room=room)

@bp.route('/rooms/delete/<int:room_id>', methods=['POST'])
@login_required
@admin_required
def delete_room(room_id):
    """Delete a room"""
    db = get_db()
    
    # Check if room has active bookings
    active_bookings = db.execute(
        'SELECT COUNT(*) as count FROM bookings WHERE room_id = ? AND status IN ("pending", "confirmed")',
        (room_id,)
    ).fetchone()['count']
    
    if active_bookings > 0:
        flash('Cannot delete room with active bookings', 'error')
    else:
        db.execute('DELETE FROM rooms WHERE id = ?', (room_id,))
        db.commit()
        flash('Room deleted successfully!', 'success')
    
    return redirect(url_for('admin.rooms'))

# ============= BOOKING MANAGEMENT =============

@bp.route('/bookings')
@login_required
@admin_required
def bookings():
    """List all bookings"""
    db = get_db()
    bookings = db.execute('''
        SELECT b.*, u.full_name, u.email, u.phone, r.room_number, r.room_type
        FROM bookings b
        JOIN users u ON b.user_id = u.id
        JOIN rooms r ON b.room_id = r.id
        ORDER BY b.created_at DESC
    ''').fetchall()
    return render_template('admin/bookings.html', bookings=bookings)

@bp.route('/bookings/update/<int:booking_id>', methods=['POST'])
@login_required
@admin_required
def update_booking_status(booking_id):
    """Update booking status"""
    status = request.form.get('status')
    db = get_db()
    
    db.execute('UPDATE bookings SET status = ? WHERE id = ?', (status, booking_id))
    
    # Update room status based on booking status
    booking = db.execute('SELECT room_id FROM bookings WHERE id = ?', (booking_id,)).fetchone()
    if status == 'confirmed':
        db.execute('UPDATE rooms SET status = "occupied" WHERE id = ?', (booking['room_id'],))
    elif status in ['cancelled', 'completed']:
        db.execute('UPDATE rooms SET status = "available" WHERE id = ?', (booking['room_id'],))
    
    db.commit()
    flash('Booking status updated successfully!', 'success')
    return redirect(url_for('admin.bookings'))

@bp.route('/bookings/delete/<int:booking_id>', methods=['POST'])
@login_required
@admin_required
def delete_booking(booking_id):
    """Delete a booking"""
    db = get_db()
    
    # Get room_id before deleting
    booking = db.execute('SELECT room_id FROM bookings WHERE id = ?', (booking_id,)).fetchone()
    
    db.execute('DELETE FROM bookings WHERE id = ?', (booking_id,))
    
    # Set room back to available
    if booking:
        db.execute('UPDATE rooms SET status = "available" WHERE id = ?', (booking['room_id'],))
    
    db.commit()
    flash('Booking deleted successfully!', 'success')
    return redirect(url_for('admin.bookings'))

# ============= USER MANAGEMENT =============

@bp.route('/users')
@login_required
@admin_required
def users():
    """List all users"""
    db = get_db()
    users = db.execute('SELECT * FROM users WHERE role = "user" ORDER BY created_at DESC').fetchall()
    return render_template('admin/users.html', users=users)

@bp.route('/users/delete/<int:user_id>', methods=['POST'])
@login_required
@admin_required
def delete_user(user_id):
    """Delete a user"""
    db = get_db()
    
    # Check if user has active bookings
    active_bookings = db.execute(
        'SELECT COUNT(*) as count FROM bookings WHERE user_id = ? AND status IN ("pending", "confirmed")',
        (user_id,)
    ).fetchone()['count']
    
    if active_bookings > 0:
        flash('Cannot delete user with active bookings', 'error')
    else:
        db.execute('DELETE FROM users WHERE id = ?', (user_id,))
        db.commit()
        flash('User deleted successfully!', 'success')
    
    return redirect(url_for('admin.users'))

# Made with Bob
