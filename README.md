# 🃏 Scrum Poker Application

A real-time web application for Scrum Planning Poker sessions. Vote on story points with your team in a fun, interactive interface!

## Features

- **Lobby System**: Create and join rooms easily
- **QR Code Sharing**: Share rooms via QR code for easy mobile access
- **Fun Avatars**: Choose from 20 unique emoji avatars
- **Real-time Voting**: See when teammates have voted (without revealing values)
- **Fibonacci Values**: Standard Scrum poker values (0, 1, 2, 3, 5, 8, 13, 21, ?, ☕)
- **Vote Reveal**: Simultaneously reveal all votes with results summary
- **Persistent Rooms**: Rooms persist during runtime even if all users leave
- **Responsive Design**: Works on desktop and mobile devices

## Tech Stack

- **Backend**: Flask + Flask-SocketIO
- **Frontend**: Tailwind CSS + Alpine.js
- **Real-time**: WebSocket (Socket.IO)
- **QR Codes**: qrcode library

## Installation

1. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Running the Application

Start the server:
```bash
python app.py
```

The application will be available at:
- Local: `http://localhost:5000`
- Network: `http://0.0.0.0:5000`

## Usage

### Creating a Room

1. Open the application in your browser
2. Enter your name and select an avatar
3. Click "Create Room" (optionally name your room)
4. You'll be redirected to the room automatically

### Joining a Room

1. From the lobby, click "Join" on any available room
2. Or scan the QR code from an existing room
3. Enter your name and select an avatar
4. Start voting!

### Voting

1. Select a card value from your personal voting panel
2. You can change your vote anytime before reveal
3. When everyone has voted, the host can click "Show All Cards"
4. View the results and average
5. Click "New Vote" to start a fresh round

## Project Structure

```
copilot/
├── app.py                 # Flask application and SocketIO handlers
├── requirements.txt       # Python dependencies
├── templates/
│   ├── lobby.html        # Lobby page with room creation/listing
│   └── room.html         # Voting room interface
├── static/
│   ├── css/              # (currently using Tailwind CDN)
│   └── js/               # (currently using Alpine.js CDN)
└── README.md             # This file
```

## How It Works

### Real-time Communication

The application uses WebSocket (Socket.IO) for real-time bidirectional communication:

- **Lobby**: Automatically updates when rooms are created or users join
- **Voting**: Instantly shows when users cast their votes (emoji indicators)
- **Reveals**: All users see revealed cards simultaneously
- **User Management**: Handles joins/leaves in real-time

### State Management

- **Server-side**: Rooms and users stored in memory (resets on restart)
- **Client-side**: Alpine.js manages reactive UI state
- **Persistence**: User preferences (name, avatar) stored in localStorage

### Security Notes

For production use, consider:
- Adding authentication
- Rate limiting
- HTTPS/WSS encryption
- Database persistence
- Room password protection
- Session management

## Customization

### Changing Avatars

Edit the `AVATARS` list in `app.py`:
```python
AVATARS = [
    '🦄', '🐉', '🦖', ...  # Add your emoji here
]
```

### Changing Fibonacci Values

Edit the `FIBONACCI_VALUES` list in `app.py`:
```python
FIBONACCI_VALUES = ['0', '1', '2', '3', '5', '8', '13', '21', '?', '☕']
```

### Styling

The application uses Tailwind CSS via CDN. To customize:
- Modify the template files directly
- Or set up a local Tailwind build process

## Browser Support

- Chrome/Edge (latest)
- Firefox (latest)
- Safari (latest)
- Mobile browsers (iOS Safari, Chrome Mobile)

## License

MIT License - Feel free to use and modify!

## Contributing

Contributions welcome! Please feel free to submit a Pull Request.
