#implement graphical window with pygame
import pygame

from game import (
    Game,
    WIDTH,
    HEIGHT,
    FPS,
    GOAL_TOP,
    GOAL_BOTTOM,
    PLAYER_RADIUS,
    PUCK_RADIUS
)
# Rink colours with RGB colour values
ICE = (234, 246, 252) #icy blue base
RED = (214, 69, 69) #red centerline lines
BLUE = (52, 120, 196) #blue line
BOARDS = (64, 84, 105) #Boarder
CREASE = (189, 220, 245) #Goal crease slightly darker shadow

# Player and Puck colours
PLAYER_ONE = (37, 99, 235)
PLAYER_TWO = (220, 38, 38)
BLACK = (23, 23, 23)
WHITE = (255, 255, 255)
SCOREBOARD = (36, 52, 71)
#note: need to return whole numbers so it aligns with the pixel coordinates

def draw_players(screen, state, font):
  #instead of writing seperate drawing code for each player, loop dictionary
    for player_id, player in state["players"].items(): 

        x = int(player["x"])
        y = int(player["y"])

        if player_id == "1":
            colour = PLAYER_ONE
        else:
            colour = PLAYER_TWO

        pygame.draw.circle(
            screen, colour, (x, y), PLAYER_RADIUS
        )

        label = font.render(player_id, True, WHITE) #surface with player number
        label_rect = label.get_rect(center=(x, y)) #centers text

        screen.blit(label, label_rect) # draws our text onto the game window


def draw_puck(screen, state):
    puck = state["puck"]

    x = int(puck["x"])
    y = int(puck["y"])

    pygame.draw.circle(
        screen, BLACK, (x, y), PUCK_RADIUS
    )


def draw_scoreboard(screen, state, font):
    score1 = state["players"]["1"]["score"]
    score2 = state["players"]["2"]["score"]

    scoreboard_rect = pygame.Rect(
        WIDTH // 2 - 125, 20, 250, 65
    )

    pygame.draw.rect(
        screen, SCOREBOARD, scoreboard_rect,
        border_radius=12
    )

    # Allows scoreboard to automatically display current score
    text = font.render(
        f"P1: {score1}  |  P2: {score2}",
        True, WHITE
    )

    text_rect = text.get_rect(
        center=scoreboard_rect.center
    )

    screen.blit(text, text_rect)

def draw_rink(screen):
    screen.fill(ICE) #fills background with a colour

    # Centre line
    pygame.draw.line(screen, RED,
                     (WIDTH // 2, 0),
                     (WIDTH // 2, HEIGHT), 4)

    # Blue lines
    pygame.draw.line(screen, BLUE,
                     (WIDTH // 3, 0),
                     (WIDTH // 3, HEIGHT), 6)

    pygame.draw.line(screen, BLUE,
                     (WIDTH * 2 // 3, 0),
                     (WIDTH * 2 // 3, HEIGHT), 6)

    # Centre faceoff circle
    pygame.draw.circle(screen, BLUE,
                       (WIDTH // 2, HEIGHT // 2), 70, 3) # // returns whole number

    pygame.draw.circle(screen, BLUE,
                       (WIDTH // 2, HEIGHT // 2), 5)

    # faceoff circles on both sides
    for x in [180, WIDTH - 180]:
        for y in [150, HEIGHT - 150]:
            pygame.draw.circle(screen, RED, (x, y), 50, 2)
            pygame.draw.circle(screen, RED, (x, y), 5)

    # Goal creases
    pygame.draw.circle(screen, RED, (0, HEIGHT // 2), 80)
    pygame.draw.circle(screen, CREASE, (0, HEIGHT // 2), 77)

    pygame.draw.circle(screen, RED, (WIDTH - 1, HEIGHT // 2), 80)
    pygame.draw.circle(screen, CREASE,
                       (WIDTH - 1, HEIGHT // 2), 77)

    # Top and bottom boards
    pygame.draw.line(screen, BOARDS, (0, 0), (WIDTH, 0), 8)
    pygame.draw.line(screen, BOARDS,
                     (0, HEIGHT - 1), (WIDTH, HEIGHT - 1), 8)

    # side boards, leaving openings for the goals
    for x in [0, WIDTH - 1]:
        pygame.draw.line(screen, BOARDS,
                         (x, 0), (x, int(GOAL_TOP)), 8)

        pygame.draw.line(screen, BOARDS,
                         (x, int(GOAL_BOTTOM)), (x, HEIGHT), 8)

        # Dashed goal line
        for y in range(int(GOAL_TOP), int(GOAL_BOTTOM), 20):
            pygame.draw.line(screen, RED,
                             (x, y), (x, y + 10), 4)

def draw_game_over(screen, state, title_font, message_font):
    if state["status"] != "finished":
        return

    # Dark transparent overlay
    overlay = pygame.Surface(
        (WIDTH, HEIGHT), pygame.SRCALPHA
    )

    overlay.fill((0, 0, 0, 170))
    screen.blit(overlay, (0, 0))

    winner = state["winner"]

    title = title_font.render(
        f"Player {winner} Wins!", True, WHITE
    )

    score1 = state["players"]["1"]["score"]
    score2 = state["players"]["2"]["score"]

    final_score = message_font.render(
        f"Final Score: {score1} - {score2}",
        True, WHITE
    )

    restart_message = message_font.render(
        "Press R to play again", True, WHITE
    )

    title_rect = title.get_rect(
        center=(WIDTH // 2, HEIGHT // 2 - 60)
    )

    score_rect = final_score.get_rect(
        center=(WIDTH // 2, HEIGHT // 2 + 10)
    )

    restart_rect = restart_message.get_rect(
        center=(WIDTH // 2, HEIGHT // 2 + 70)
    )

    screen.blit(title, title_rect)
    screen.blit(final_score, score_rect)
    screen.blit(restart_message, restart_rect)

def get_inputs():
    keys = pygame.key.get_pressed() 

    return {
        "1": {
            "up": keys[pygame.K_w],
            "down": keys[pygame.K_s],
            "left": keys[pygame.K_a],
            "right": keys[pygame.K_d]
        },
        "2": {
            "up": keys[pygame.K_UP],
            "down": keys[pygame.K_DOWN],
            "left": keys[pygame.K_LEFT],
            "right": keys[pygame.K_RIGHT]
        }
    }

def main():
    pygame.init()

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Ice Hockey")

    clock = pygame.time.Clock()
    
    player_font = pygame.font.Font(None, 24)
    score_font = pygame.font.Font(None, 36)
    title_font = pygame.font.Font(None, 64)
    message_font = pygame.font.Font(None, 36)

    game = Game() #creates instance of the class
    game.status = "playing" #currently running offline match so not waiting for connections

    running = True

    while running:
       # Time passed since previous frame, in seconds
        dt = clock.tick(FPS) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:

                # Restart after the match finishes
                if event.key == pygame.K_r:
                    if game.status == "finished":
                        game.restart()

                # Exit using Escape
                if event.key == pygame.K_ESCAPE:
                    running = False

        if not running:
            break

        # Get keyboard input and update the game
        inputs = get_inputs()
        game.update(inputs, dt)

        state = game.get_state()

        draw_rink(screen)
        draw_players(screen,state,player_font)
        draw_puck(screen, state)
        draw_scoreboard(screen,state,score_font)

        # Display winner if the game has finished
        draw_game_over(
            screen, state, title_font, message_font
        )
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
