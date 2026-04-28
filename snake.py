"""
Classic Snake Game with Scoreboard
Single file implementation using pygame
"""

import pygame
import random
import sys

# Constants
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
GRID_SIZE = 20
CELL_SIZE = 20
FPS = 10

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
DARK_GREEN = (0, 180, 0)
GRAY = (100, 100, 100)
YELLOW = (255, 255, 0)

# Directions
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)


class Snake:
    def __init__(self):
        start_x = WINDOW_WIDTH // 2 // CELL_SIZE * CELL_SIZE
        start_y = WINDOW_HEIGHT // 2 // CELL_SIZE * CELL_SIZE
        self.body = [(start_x, start_y)]
        self.direction = RIGHT
        self.next_direction = RIGHT
        self.grow_flag = False

    def head(self):
        return self.body[0]

    def set_direction(self, direction):
        # Prevent reversing direction
        if (direction[0] != -self.direction[0] or direction[1] != -self.direction[1]):
            self.next_direction = direction

    def move(self):
        self.direction = self.next_direction
        x, y = self.head()
        new_head = (x + self.direction[0] * CELL_SIZE, y + self.direction[1] * CELL_SIZE)
        self.body.insert(0, new_head)
        if not self.grow_flag:
            self.body.pop()
        else:
            self.grow_flag = False

    def grow(self):
        self.grow_flag = True

    def check_collision(self):
        x, y = self.head()
        # Wall collision
        if x < 0 or x >= WINDOW_WIDTH or y < 0 or y >= WINDOW_HEIGHT:
            return True
        # Self collision
        if self.head() in self.body[1:]:
            return True
        return False

    def draw(self, surface):
        for i, segment in enumerate(self.body):
            color = DARK_GREEN if i == 0 else GREEN
            rect = pygame.Rect(segment[0], segment[1], CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(surface, color, rect)
            pygame.draw.rect(surface, BLACK, rect, 1)


class Food:
    def __init__(self):
        self.position = (0, 0)
        self.randomize()

    def randomize(self):
        max_x = (WINDOW_WIDTH // CELL_SIZE) - 1
        max_y = (WINDOW_HEIGHT // CELL_SIZE) - 1
        self.position = (
            random.randint(0, max_x) * CELL_SIZE,
            random.randint(0, max_y) * CELL_SIZE,
        )

    def draw(self, surface):
        rect = pygame.Rect(self.position[0], self.position[1], CELL_SIZE, CELL_SIZE)
        pygame.draw.circle(surface, RED, rect.center, CELL_SIZE // 2)


class Scoreboard:
    def __init__(self):
        self.score = 0
        self.high_score = 0
        self.load_high_score()
        self.font = pygame.font.SysFont("Arial", 24, bold=True)

    def load_high_score(self):
        try:
            with open("snake_highscore.txt", "r") as f:
                self.high_score = int(f.read().strip())
        except (FileNotFoundError, ValueError):
            self.high_score = 0

    def save_high_score(self):
        try:
            with open("snake_highscore.txt", "w") as f:
                f.write(str(self.high_score))
        except Exception:
            pass

    def add_score(self, points=10):
        self.score += points
        if self.score > self.high_score:
            self.high_score = self.score
            self.save_high_score()

    def reset(self):
        self.score = 0

    def draw(self, surface):
        score_text = self.font.render(f"Score: {self.score}", True, WHITE)
        high_text = self.font.render(f"High Score: {self.high_score}", True, YELLOW)
        surface.blit(score_text, (10, 10))
        surface.blit(high_text, (10, 40))


def show_game_over(screen, scoreboard):
    overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
    overlay.set_alpha(180)
    overlay.fill(BLACK)
    screen.blit(overlay, (0, 0))

    title_font = pygame.font.SysFont("Arial", 48, bold=True)
    font = pygame.font.SysFont("Arial", 24)
    small_font = pygame.font.SysFont("Arial", 18)

    texts = [
        (title_font, "GAME OVER", RED),
        (font, f"Score: {scoreboard.score}", WHITE),
        (font, f"High Score: {scoreboard.high_score}", YELLOW),
        (small_font, "Press SPACE to play again", GRAY),
        (small_font, "Press ESC to quit", GRAY),
    ]

    total_h = sum(t[0].size(t[1])[1] for t in texts) + (len(texts) - 1) * 20
    start_y = (WINDOW_HEIGHT - total_h) // 2

    y = start_y
    for font, text, color in texts:
        rendered = font.render(text, True, color)
        x = (WINDOW_WIDTH - rendered.get_width()) // 2
        screen.blit(rendered, (x, y))
        y += rendered.get_height() + 20

    pygame.display.flip()

    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    return True
                if event.key == pygame.K_ESCAPE:
                    return False
    return False


def main():
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Classic Snake Game")
    clock = pygame.time.Clock()

    scoreboard = Scoreboard()
    running = True

    while running:
        snake = Snake()
        food = Food()
        scoreboard.reset()
        game_over = False

        while not game_over:
            # Event handling
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP or event.key == pygame.K_w:
                        snake.set_direction(UP)
                    elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                        snake.set_direction(DOWN)
                    elif event.key == pygame.K_LEFT or event.key == pygame.K_a:
                        snake.set_direction(LEFT)
                    elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                        snake.set_direction(RIGHT)
                    elif event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        sys.exit()

            # Move snake
            snake.move()

            # Check collision
            if snake.check_collision():
                game_over = True
                break

            # Check food collision
            if snake.head() == food.position:
                snake.grow()
                scoreboard.add_score()
                food.randomize()
                # Make sure food doesn't spawn on snake body
                while food.position in snake.body:
                    food.randomize()

            # Draw everything
            screen.fill(BLACK)
            snake.draw(screen)
            food.draw(screen)
            scoreboard.draw(screen)
            pygame.display.flip()
            clock.tick(FPS)

        # Game over screen
        play_again = show_game_over(screen, scoreboard)
        if not play_again:
            running = False

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
