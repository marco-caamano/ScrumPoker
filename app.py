from flask import Flask, render_template, request, session, url_for
from flask_socketio import SocketIO, emit, join_room, leave_room
import qrcode
import io
import base64
from datetime import datetime
import secrets

app = Flask(__name__)
app.config['SECRET_KEY'] = secrets.token_hex(16)
socketio = SocketIO(app, cors_allowed_origins="*")

# In-memory storage for rooms and users
rooms = {}
users = {}

AVATARS = [
    '🦄', '🐉', '🦖', '🦕', '🐙', '��', '🦈', '🐡', '🦐', '🦞',
    '🦀', '🐢', '🦎', '🐍', '🦘', '🦥', '🦦', '🦨', '🦡', '🦔'
]

FIBONACCI_VALUES = ['0', '1', '2', '3', '5', '8', '13', '21', '?', '☕']

@app.route('/')
def lobby():
    return render_template('lobby.html', avatars=AVATARS)

@app.route('/room/<room_id>')
def room(room_id):
    if room_id not in rooms:
        rooms[room_id] = {
            'id': room_id,
            'name': f'Room {room_id}',
            'users': {},
            'votes': {},
            'revealed': False,
            'created_at': datetime.now().isoformat()
        }
    
    # Generate QR code
    room_url = url_for('room', room_id=room_id, _external=True)
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(room_url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Convert to base64
    buffer = io.BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    qr_code = base64.b64encode(buffer.getvalue()).decode()
    
    return render_template('room.html', 
                         room_id=room_id,
                         room_name=rooms[room_id]['name'],
                         avatars=AVATARS, 
                         fibonacci=FIBONACCI_VALUES,
                         qr_code=qr_code,
                         room_url=room_url)

@socketio.on('connect')
def handle_connect():
    print(f'Client connected: {request.sid}')

@socketio.on('disconnect')
def handle_disconnect():
    sid = request.sid
    if sid in users:
        user_data = users[sid]
        room_id = user_data.get('room_id')
        
        if room_id and room_id in rooms:
            # Remove user from room
            rooms[room_id]['users'].pop(sid, None)
            rooms[room_id]['votes'].pop(sid, None)
            
            # Notify others in the room
            emit('user_left', {
                'user_id': sid,
                'users': list(rooms[room_id]['users'].values())
            }, room=room_id)
        
        del users[sid]
    print(f'Client disconnected: {sid}')

@socketio.on('join_lobby')
def handle_join_lobby():
    room_list = [{
        'id': room_id,
        'name': room_data['name'],
        'user_count': len(room_data['users']),
        'created_at': room_data['created_at']
    } for room_id, room_data in rooms.items()]
    
    emit('room_list', {'rooms': room_list})

@socketio.on('create_room')
def handle_create_room(data):
    room_id = secrets.token_urlsafe(8)
    room_name = data.get('name', f'Room {room_id}')
    
    rooms[room_id] = {
        'id': room_id,
        'name': room_name,
        'users': {},
        'votes': {},
        'revealed': False,
        'created_at': datetime.now().isoformat()
    }
    
    emit('room_created', {'room_id': room_id})

@socketio.on('delete_room')
def handle_delete_room(data):
    room_id = data['room_id']
    
    if room_id not in rooms:
        emit('room_delete_error', {'message': 'Room not found'})
        return
    
    # Check if room is empty
    if len(rooms[room_id]['users']) > 0:
        emit('room_delete_error', {'message': 'Cannot delete room with users inside'})
        return
    
    # Delete the room
    del rooms[room_id]
    
    # Broadcast to lobby that room was deleted
    emit('room_deleted', {'room_id': room_id}, broadcast=True)

@socketio.on('join_room_session')
def handle_join_room(data):
    room_id = data['room_id']
    username = data['username']
    avatar = data['avatar']
    is_observer = data.get('isObserver', False)
    sid = request.sid
    
    # Store user data
    users[sid] = {
        'id': sid,
        'username': username,
        'avatar': avatar,
        'room_id': room_id,
        'isObserver': is_observer
    }
    
    # Join the SocketIO room
    join_room(room_id)
    
    # Add user to room
    if room_id in rooms:
        rooms[room_id]['users'][sid] = {
            'id': sid,
            'username': username,
            'avatar': avatar,
            'isObserver': is_observer
        }
        
        # Send current room state to the joining user
        emit('room_state', {
            'users': list(rooms[room_id]['users'].values()),
            'votes': rooms[room_id]['votes'],
            'revealed': rooms[room_id]['revealed']
        })
        
        # Notify others about the new user
        emit('user_joined', {
            'user': users[sid],
            'users': list(rooms[room_id]['users'].values())
        }, room=room_id, include_self=False)

@socketio.on('cast_vote')
def handle_vote(data):
    room_id = data['room_id']
    vote_value = data['value']
    sid = request.sid
    
    if room_id in rooms and sid in users:
        # Don't allow observers to vote
        if users[sid].get('isObserver', False):
            return
            
        rooms[room_id]['votes'][sid] = {
            'user_id': sid,
            'value': vote_value,
            'username': users[sid]['username'],
            'avatar': users[sid]['avatar']
        }
        
        # Count only non-observer users for vote completion
        voting_users = [u for u in rooms[room_id]['users'].values() if not u.get('isObserver', False)]
        all_voted = len(rooms[room_id]['votes']) == len(voting_users)
        
        # Broadcast vote status (without revealing value)
        emit('vote_updated', {
            'user_id': sid,
            'has_voted': True,
            'votes': {k: {'user_id': k, 'has_voted': True} for k in rooms[room_id]['votes'].keys()},
            'all_voted': all_voted
        }, room=room_id)

@socketio.on('reveal_votes')
def handle_reveal(data):
    room_id = data['room_id']
    
    if room_id in rooms:
        rooms[room_id]['revealed'] = True
        
        # Broadcast all votes
        emit('votes_revealed', {
            'votes': rooms[room_id]['votes'],
            'revealed': True
        }, room=room_id)

@socketio.on('restart_vote')
def handle_restart(data):
    room_id = data['room_id']
    
    if room_id in rooms:
        rooms[room_id]['votes'] = {}
        rooms[room_id]['revealed'] = False
        
        # Broadcast restart
        emit('vote_restarted', {
            'votes': {},
            'revealed': False
        }, room=room_id)

@socketio.on('toggle_observer')
def handle_toggle_observer(data):
    room_id = data['room_id']
    is_observer = data['isObserver']
    sid = request.sid
    
    if room_id in rooms and sid in users:
        # Update user status
        users[sid]['isObserver'] = is_observer
        rooms[room_id]['users'][sid]['isObserver'] = is_observer
        
        # If switching to observer, remove their vote
        if is_observer and sid in rooms[room_id]['votes']:
            del rooms[room_id]['votes'][sid]
        
        # Broadcast updated user list
        emit('user_updated', {
            'users': list(rooms[room_id]['users'].values()),
            'votes': rooms[room_id]['votes']
        }, room=room_id)

if __name__ == '__main__':
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)
