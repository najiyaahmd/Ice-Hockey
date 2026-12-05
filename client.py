#implement graphical window with pygame
import pygame

from game import WIDTH, HEIGHT, FPS, GOAL_TOP, GOAL_BOTTOM

# Rink colours with RGB colour values
ICE = (234, 246, 252) #icy blue base
RED = (214, 69, 69) #red centerline lines
BLUE = (52, 120, 196) #blue line
BOARDS = (64, 84, 105) #Boarder
CREASE = (189, 220, 245) #Goal crease slightly darker shadow

#note: need to return whole numbers so it aligns with the pixel coordinates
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


def main():
    pygame.init()

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Ice Hockey")

    clock = pygame.time.Clock()
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        draw_rink(screen)

        pygame.display.flip()
        clock.tick(FPS) #maintain max frames

    pygame.quit()


if __name__ == "__main__":
    main()
