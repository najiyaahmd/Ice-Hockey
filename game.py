
# Game constants
WIDTH = 1000 # of rink
HEIGHT = 600  
FPS = 60
TICK_RATE = 60

# Player settings
PLAYER_RADIUS = 20
PLAYER_SPEED = 300

# Puck settings
PUCK_RADIUS = 9 
PUCK_SHOOT_SPEED = 600
PUCK_MAX_SPEED = 800

# Goal settings
GOAL_HEIGHT = 160
WINNING_SCORE = 5

GOAL_TOP = (HEIGHT - GOAL_HEIGHT) / 2
GOAL_BOTTOM = (HEIGHT + GOAL_HEIGHT) / 2


class Game:
    def __init__(self): #automatically runs whenver creating a new game
        self.players = {
            "1": {
                "x": WIDTH / 4,
                "y": HEIGHT / 2,
                "score": 0
            },
            "2": {
                "x": WIDTH * 3 / 4,
                "y": HEIGHT / 2,
                "score": 0
            }
        }

        self.puck = {
            "x": WIDTH / 2,
            "y": HEIGHT / 2,
            "vx": 0.0, # horizontal velocity 
            "vy": 0.0 # vertical velocity
        }

        self.tick = 0
        self.status = "waiting"
        self.winner = None

    def get_state(self): #returns the games state
        return {
            "type": "state",
            "tick": self.tick,
            "players": {
                player_id: player.copy()
                for player_id, player in self.players.items()
            },
            "puck": self.puck.copy(),
            "status": self.status,
            "winner": self.winner
        }

#teammate will call game.get_state()
#server will convert the game state to JSON
# server will transmit it using TCP/UDP
#client will recieve and render game

#ensures testing code only runs when we execute this file directly
if __name__ == "__main__": 
    import json

    game = Game()
    print(json.dumps(game.get_state(), indent=4))
