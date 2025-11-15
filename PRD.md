# Scrum Planner

Web application that implements a online dynamic Scrum Task Voting system

## Features
- Supports a Lobby where new rooms can be created. Existing rooms are listed and the user can select to either enter a room or create a room to enter
- Rooms can be shared via a QR Code so its is easy to share and users can enter directly into the room
- When a user first connects to the lobby or a room they must pick out a name and select an avatar (create some funny avatars)
- The Room will show 1 card per user that is face down.
- The controls are buttons to:
-- Show all cards
-- Restart vote (or vote for a new story)
- The users will be listed
- Each user will have a personal UI that will show the room plus the card value they want to vote. Values should be the typical fibonacci values for scrum
- When a user selects their score the card will be selected and the vote talied. The user can change their vote as long as the Results have not been triggered
- On the Room view the cards for each user will display an icon emoji when the vote is pending, and a different emoji when the vote is cast. This way you can tell when everyone has voted
- Rooms will persist at runtime even if all users leave a room, they can re-enter the room at a later date. The rooms do not need to survive an application restart


## Tech Stack
The application will use:
- Flask
- Tailwind CSS
- Alpine.js

