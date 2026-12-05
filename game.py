import math 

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
PUCK_MAX_SPEED = 800
PUCK_FRICTION = 0.9
PUCK_STOP_SPEED = 5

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

    def move_player(self, player_id, inputs, dt):
        player = self.players[player_id]

        dx = 0 #horizontal movement 
        dy = 0 #vertical movement

        #movement direction
        #seperate because keys can be pressed at the same time
        if inputs["up"]:
            dy -= 1

        if inputs["down"]:
            dy += 1

        if inputs["left"]:
            dx -= 1

        if inputs["right"]:
            dx += 1

        # Normalize diagonal movement
        # have to do this because without it, moving diagonally would b
        # faster than moving in a straight line
        #eg 300p/s up + 300p/s right will have a combined speed of approx 424p/s
        length = math.sqrt(dx ** 2 + dy ** 2) #pythagorean theorem

        #changes vector length to 1 while preserving direction 
        #i.e: W + D -> 1 WD not, 1.44 WD
        if length > 0:
            dx /= length
            dy /= length

        # Update player position with normalized direction
        #dt = delta time: the amt of time passed since last update
        #recall: distane = speed x time
        player["x"] += dx * PLAYER_SPEED * dt
        player["y"] += dy * PLAYER_SPEED * dt

        self.keep_player_in_bounds(player)

    def keep_player_in_bounds(self, player):
        player["x"] = max(
            PLAYER_RADIUS,
            min(player["x"], WIDTH - PLAYER_RADIUS)
        )

        player["y"] = max(
            PLAYER_RADIUS,
            min(player["y"], HEIGHT - PLAYER_RADIUS)
        )


    def move_puck(self, dt):
        self.puck["x"] += self.puck["vx"] * dt
        self.puck["y"] += self.puck["vy"] * dt

        self.handle_puck_boundaries()

    #so puck can go in the goal (no collision)
    #true when the entire puck fits btwn goalposts
    def puck_in_goal_opening(self):
        return (
            GOAL_TOP + PUCK_RADIUS
            <= self.puck["y"]
            <= GOAL_BOTTOM - PUCK_RADIUS
        )
    
    def handle_puck_boundaries(self):
        puck = self.puck

        # Top boundary
        if puck["y"] < PUCK_RADIUS:
            puck["y"] = PUCK_RADIUS
            puck["vy"] = abs(puck["vy"])

        # Bottom boundary
        if puck["y"] > HEIGHT - PUCK_RADIUS:
            puck["y"] = HEIGHT - PUCK_RADIUS
            puck["vy"] = -abs(puck["vy"])

        # Only bounce off side boards outside goal openings
        if not self.puck_in_goal_opening():

          # Left boundary
          if puck["x"] < PUCK_RADIUS:
            puck["x"] = PUCK_RADIUS
            puck["vx"] = abs(puck["vx"]) #abs ensures puck travels in right direction

          # Right boundary
          if puck["x"] > WIDTH - PUCK_RADIUS:
            puck["x"] = WIDTH - PUCK_RADIUS
            puck["vx"] = -abs(puck["vx"])

    def handle_player_collision(self):
        player1 = self.players["1"]
        player2 = self.players["2"]

        dx = player2["x"] - player1["x"]
        dy = player2["y"] - player1["y"]

        distance = math.sqrt(dx ** 2 + dy ** 2)
        min_distance = PLAYER_RADIUS * 2

        if distance >= min_distance:
            return

        # Calculate the collision direction
        if distance == 0:
            nx = 1
            ny = 0
        else:
            nx = dx / distance
            ny = dy / distance

        # Calculate how much the players overlap
        overlap = min_distance - distance

        # Move both players apart equally
        player1["x"] -= nx * overlap / 2
        player1["y"] -= ny * overlap / 2

        player2["x"] += nx * overlap / 2
        player2["y"] += ny * overlap / 2

        self.keep_player_in_bounds(player1)
        self.keep_player_in_bounds(player2)


    def handle_player_puck_collision(self, player_id, vx, vy):
        player = self.players[player_id]
        puck = self.puck

        dx = puck["x"] - player["x"]
        dy = puck["y"] - player["y"]

        distance = math.sqrt(dx ** 2 + dy ** 2)
        min_distance = PLAYER_RADIUS + PUCK_RADIUS

        if distance > min_distance:
            return

        # Calculate direction from player to puck
        if distance == 0:
            speed = math.sqrt(vx ** 2 + vy ** 2)

            if speed > 0:
                nx = vx / speed
                ny = vy / speed
            else:
                nx = 1
                ny = 0
        else:
            nx = dx / distance
            ny = dy / distance

        # Move puck outside the player
        puck["x"] = player["x"] + nx * min_distance
        puck["y"] = player["y"] + ny * min_distance

        # Calculate relative velocity
        relative_vx = puck["vx"] - vx
        relative_vy = puck["vy"] - vy

        normal_speed = relative_vx * nx + relative_vy * ny

        # Apply an impulse only when objects are approaching
        if normal_speed < 0:
            impulse = -1.5 * normal_speed

            puck["vx"] += impulse * nx
            puck["vy"] += impulse * ny

        self.limit_puck_speed()
        self.handle_puck_boundaries()

    def limit_puck_speed(self):
        puck = self.puck

        speed = math.sqrt(
            puck["vx"] ** 2 + puck["vy"] ** 2
        )

        if speed > PUCK_MAX_SPEED:
            puck["vx"] *= PUCK_MAX_SPEED / speed
            puck["vy"] *= PUCK_MAX_SPEED / speed
    
    def apply_puck_friction(self, dt):
        puck = self.puck

        #puck retains 80% of its velocity after 1 sec, assuming no more collisions
        #use dt so u lose 20% o its speed every second, not every frame
        friction_factor = PUCK_FRICTION ** dt

        puck["vx"] *= friction_factor
        puck["vy"] *= friction_factor

        speed = math.sqrt(
            puck["vx"] ** 2 + puck["vy"] ** 2
        )

        #prevents puck from being super slow forever
        if speed < PUCK_STOP_SPEED: 
            puck["vx"] = 0.0
            puck["vy"] = 0.0

    def reset_positions(self):
        self.players["1"]["x"] = WIDTH / 4
        self.players["1"]["y"] = HEIGHT / 2

        self.players["2"]["x"] = WIDTH * 3 / 4
        self.players["2"]["y"] = HEIGHT / 2

        self.puck["x"] = WIDTH / 2
        self.puck["y"] = HEIGHT / 2

        self.puck["vx"] = 0.0
        self.puck["vy"] = 0.0

    def check_goal(self):
        puck = self.puck

        if not self.puck_in_goal_opening():
            return False

        scorer = None

        # Player 2 scores in the left goal
        if puck["x"] <= -PUCK_RADIUS:
            scorer = "2"

        # Player 1 scores in the right goal
        elif puck["x"] >= WIDTH + PUCK_RADIUS:
            scorer = "1"

        if scorer is None:
            return False

        self.players[scorer]["score"] += 1

        # Check whether the player has won
        if self.players[scorer]["score"] >= WINNING_SCORE:
            self.status = "finished"
            self.winner = int(scorer)

        self.reset_positions()

        return True
    
    def restart(self):
        self.players["1"]["score"] = 0
        self.players["2"]["score"] = 0

        self.reset_positions()

        self.status = "playing"
        self.winner = None

    def update(self, inputs, dt):
        if self.status != "playing":
            return

        if dt <= 0:
            return

        # Prevent large jumps if the game temporarily freezes
        dt = min(dt, 0.1)

        # Split movement into smaller physics steps
        steps = max(1, math.ceil(dt * 120))
        step_dt = dt / steps

        goal_scored = False

        for _ in range(steps):
            player_velocities = {}

            # Move both players and calculate their velocities
            for player_id, player in self.players.items():
                old_x = player["x"]
                old_y = player["y"]

                self.move_player(
                    player_id, inputs[player_id], step_dt
                )

                vx = (player["x"] - old_x) / step_dt
                vy = (player["y"] - old_y) / step_dt

                player_velocities[player_id] = (vx, vy)

            # Resolve player collisions
            for _ in range(4):
                self.handle_player_collision()

            # Move puck and check boundaries
            self.move_puck(step_dt)

            # Check if the puck has entered a goal
            if self.check_goal():
                break

            # Check collisions between each player and puck
            for player_id in self.players:
                vx, vy = player_velocities[player_id]

                self.handle_player_puck_collision(
                    player_id, vx, vy
                )

                # A collision may push the puck into a goal
                if self.check_goal():
                    goal_scored = True
                    break
            if goal_scored:
                break   
            # Gradually slow down the puck
            self.apply_puck_friction(step_dt)

        self.tick += 1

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
