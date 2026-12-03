# Ice Hockey

A real-time, two-player, ice hockey game developed using Python, Pygame, and TCP/UDP socket programming.

## Project Objective

The objective of this project is to develop a multiplayer networked game and investigate the differences between TCP and UDP communication in real time interactive applications.

The project will evaluate how latency, jitter, packet loss, and transport protocol reliability affect gameplay responsiveness and synchronization.

## Technologies

- Python 3
- Pygame 2.6.1
- Python Socket API
- TCP
- UDP
- JSON
- Git and GitHub
- Wireshark

## Project Structure

- game.py : Core game logic, physics, collisions, and scoring
- client.py : Pygame rendering, keyboard input, and client-side gameplay 
- server.py : Server and game synchronization
- network.py : TCP/UDP communication, message encoding and decoding 
- network_test.py : Network performance testing 
- requirements.txt : Python project dependencies 
- README.md : Project documentation 

## Division of Responsibilities

### Developer 1: Najiya Ahmad — Game and Client

- Implement game.py.
- Implement client.py.
- Design and render the hockey rink.
- Implement player movement.
- Implement puck physics and shooting.
- Implement collisions and scoring.
- Integrate the client with the networking interface.

### Developer 2: Hanzala Ahmad — Server and Networking

- Implement server.py.
- Implement network.py.
- Implement network_test.py.
- Establish TCP and UDP communication.
- Manage player connections and disconnections.
- Implement authoritative server synchronization.
- Implement network performance measurement.

### Shared Responsibilities

- Agree on game rules and communication protocols.
- Integrate and test multiplayer gameplay.
- Compare TCP and UDP performance.
- Conduct network experiments.
- Prepare the final report and demonstration.

### Game Rules

1. Two players participate in each match
2. Both players can move freely around the rink 
3. Players cannot leave the playing area.
4. Players can collide with each other and the puck.
5. Players can move the puck through physical contact.
6. Players can shoot the puck using a dedicated shooting button when within shooting range.
7. The puck gradually slows down due to friction.
8. The puck rebounds off the rink boundaries outside the goal openings.
9. A goal is awarded when the puck fully crosses the opponent's goal line within the goal opening
10. Player and puck positions reset after each goal.
11. The first player to score five goals wins.

## Game Controls

### Local Multiplayer

Player 1 will use keys 'W' 'A' 'S' and 'D' to move around and 'Q' to shoot.
Player 2 will use the arrow keys and spacebar to shoot.

### Network Multiplayer

Each client controls only its assigned player.
WASD or arrow keys will control movement, and Space will control shooting.

Movement and physics will be time-based rather than frame-based.

Physics constants, including friction, shooting range, and shooting cooldown, will be tuned during development.

## Coordinate System

- The origin (0, 0) is the top-left corner.
- Positive X values move right, Positive Y values move down.
- Positions represent the centres of players and the puck.
- Positions are measured in pixels.
- Velocities are measured in pixels per second.
- 

## Network Architecture

The project uses a client-server architecture with an authoritative server.
Both clients communicate directly with the server rather than with each other.

### Client Responsibilities

- Capture keyboard input.
- Send player input to the server.
- Receive game state updates.
- Render players, puck, rink, and scores.
- Display connection and game status.

### Server Responsibilities

- Accept and manage player connections.
- Assign player IDs.
- Process player inputs.
- Update game physics.
- Handle collisions and shooting.
- Calculate scores.
- Determine the winner.
- Broadcast authoritative game state.

The client must not independently determine authoritative player positions, scores, or game outcomes.

## Network Configuration

- TCP port: 5000
- UDP port: 5001
- Server tick rate: 60 Hz
- Client frame rate: 60 FPS
- Input and state update rate: 60 Hz
- UTF-8 encoded JSON messages
- TCP messages separated by newline characters
- One JSON message per UDP datagram

## Communication Protocol

### Join Message

Client to server:

```json
{
    "type": "join"
}
```

Requests to join the game.

### Welcome Message

Server to client:

```json
{
    "type": "welcome",
    "player_id": 1
}
```

Assigns the client a player ID of either 1 or 2.

### Input Message

Client to server:

```json
{
    "type": "input",
    "seq": 42,
    "up": true,
    "down": false,
    "left": false,
    "right": true,
    "shoot": false
}
```

The sequence number increases with every input message.

Movement and shooting fields represent the current keyboard input state.

The server identifies the player using the established TCP connection or registered UDP endpoint.

### Game State Message

Server to client:

```json
{
    "type": "state",
    "tick": 150,
    "players": {
        "1": {
            "x": 250.0,
            "y": 300.0,
            "score": 0
        },
        "2": {
            "x": 750.0,
            "y": 300.0,
            "score": 0
        }
    },
    "puck": {
        "x": 500.0,
        "y": 300.0,
        "vx": 0.0,
        "vy": 0.0
    },
    "status": "playing",
    "winner": null
}
```

Each state message contains a complete snapshot of the current game.

The tick number increases with each server simulation update.

Possible game statuses:

- waiting
- playing
- finished

The winner is null until the game finishes, after which it contains the winning player's ID.


