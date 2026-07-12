"""
TUGAS PRAKTIKUM SESI 14 - KONSEP TEKNIK PEMBANGUNAN GAME AI
Board Game: Pong dengan AI Opponent

Deskripsi:
Permainan Pong sederhana menggunakan Pygame. Pemain mengendalikan paddle
kiri dengan tombol W/S atau panah atas/bawah, sedangkan paddle kanan
dikendalikan oleh AI yang mengikuti pergerakan bola secara otomatis.
"""

import pygame
import random
import sys

# ---------------------------------------------------------------------------
# 1. KONFIGURASI DASAR
# ---------------------------------------------------------------------------
pygame.init()

WIDTH, HEIGHT = 800, 500
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Pong Game - AI Opponent")

FPS = 60
CLOCK = pygame.time.Clock()

# Warna (nuansa arcade: hitam + putih + aksen hijau neon)
BLACK = (10, 10, 10)
WHITE = (240, 240, 240)
GREEN = (57, 255, 20)
GRAY = (90, 90, 90)

FONT_SCORE = pygame.font.SysFont("consolas", 48, bold=True)
FONT_INFO = pygame.font.SysFont("consolas", 20)

PADDLE_WIDTH, PADDLE_HEIGHT = 12, 90
BALL_SIZE = 14

PLAYER_SPEED = 7
AI_SPEED = 5          # AI dibuat sedikit lebih lambat dari pemain agar fair
BALL_SPEED_X = 6
BALL_SPEED_Y = 6

WINNING_SCORE = 10


# ---------------------------------------------------------------------------
# 2. CLASS PADDLE
# ---------------------------------------------------------------------------
class Paddle:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, PADDLE_WIDTH, PADDLE_HEIGHT)
        self.speed = 0

    def move(self, dy):
        self.rect.y += dy
        # Batasi paddle agar tidak keluar layar
        self.rect.y = max(0, min(HEIGHT - PADDLE_HEIGHT, self.rect.y))

    def draw(self, win):
        pygame.draw.rect(win, WHITE, self.rect, border_radius=4)


# ---------------------------------------------------------------------------
# 3. CLASS BALL
# ---------------------------------------------------------------------------
class Ball:
    def __init__(self):
        self.rect = pygame.Rect(
            WIDTH // 2 - BALL_SIZE // 2, HEIGHT // 2 - BALL_SIZE // 2,
            BALL_SIZE, BALL_SIZE
        )
        self.reset()

    def reset(self):
        self.rect.center = (WIDTH // 2, HEIGHT // 2)
        self.dx = BALL_SPEED_X * random.choice((1, -1))
        self.dy = BALL_SPEED_Y * random.choice((1, -1))

    def move(self):
        self.rect.x += self.dx
        self.rect.y += self.dy

        # Pantulan di dinding atas & bawah
        if self.rect.top <= 0 or self.rect.bottom >= HEIGHT:
            self.dy *= -1

    def draw(self, win):
        pygame.draw.ellipse(win, GREEN, self.rect)


# ---------------------------------------------------------------------------
# 4. CLASS GAME (mengatur skor, tabrakan, AI, dan render)
# ---------------------------------------------------------------------------
class PongGame:
    def __init__(self):
        self.player = Paddle(30, HEIGHT // 2 - PADDLE_HEIGHT // 2)
        self.ai = Paddle(WIDTH - 30 - PADDLE_WIDTH, HEIGHT // 2 - PADDLE_HEIGHT // 2)
        self.ball = Ball()
        self.score_player = 0
        self.score_ai = 0
        self.running = True

    # --- Kontrol pemain -----------------------------------------------
    def handle_player_input(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            self.player.move(-PLAYER_SPEED)
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            self.player.move(PLAYER_SPEED)

    # --- Logika AI sederhana (rule-based tracking) ---------------------
    def handle_ai(self):
        paddle_center = self.ai.rect.centery
        ball_center = self.ball.rect.centery

        # AI hanya bergerak jika bola cukup jauh dari posisi tengah paddle,
        # supaya gerakannya tidak "gemetar" (deadzone kecil)
        if paddle_center < ball_center - 10:
            self.ai.move(AI_SPEED)
        elif paddle_center > ball_center + 10:
            self.ai.move(-AI_SPEED)

    # --- Tabrakan bola dengan paddle ------------------------------------
    def handle_collisions(self):
        if self.ball.rect.colliderect(self.player.rect) and self.ball.dx < 0:
            self.ball.dx *= -1
            self._add_spin(self.player)
        elif self.ball.rect.colliderect(self.ai.rect) and self.ball.dx > 0:
            self.ball.dx *= -1
            self._add_spin(self.ai)

    def _add_spin(self, paddle):
        # Efek "spin": arah vertikal bola dipengaruhi titik tumbukan pada paddle
        offset = (self.ball.rect.centery - paddle.rect.centery) / (PADDLE_HEIGHT / 2)
        self.ball.dy = int(BALL_SPEED_Y * offset) or self.ball.dy

    # --- Penilaian skor (fix: skor diberikan ke pemain yang BENAR) -----
    def handle_scoring(self):
        if self.ball.rect.left <= 0:
            # Bola melewati sisi KIRI -> AI yang mencetak poin
            self.score_ai += 1
            self.ball.reset()
        elif self.ball.rect.right >= WIDTH:
            # Bola melewati sisi KANAN -> Pemain yang mencetak poin
            self.score_player += 1
            self.ball.reset()

    # --- Render tampilan -------------------------------------------------
    def draw(self):
        WIN.fill(BLACK)

        # Garis tengah putus-putus (ciri khas Pong)
        for y in range(0, HEIGHT, 25):
            pygame.draw.rect(WIN, GRAY, (WIDTH // 2 - 2, y, 4, 15))

        self.player.draw(WIN)
        self.ai.draw(WIN)
        self.ball.draw(WIN)

        score_text = FONT_SCORE.render(
            f"{self.score_player}   {self.score_ai}", True, WHITE
        )
        WIN.blit(score_text, (WIDTH // 2 - score_text.get_width() // 2, 20))

        info_text = FONT_INFO.render(
            "W/S atau panah atas-bawah untuk bergerak | ESC untuk keluar",
            True, GRAY
        )
        WIN.blit(info_text, (WIDTH // 2 - info_text.get_width() // 2, HEIGHT - 30))

        if max(self.score_player, self.score_ai) >= WINNING_SCORE:
            winner = "PEMAIN" if self.score_player > self.score_ai else "AI"
            win_text = FONT_SCORE.render(f"{winner} MENANG!", True, GREEN)
            WIN.blit(
                win_text,
                (WIDTH // 2 - win_text.get_width() // 2, HEIGHT // 2 - 24)
            )

        pygame.display.flip()

    # --- Loop utama --------------------------------------------------------
    def run(self):
        while self.running:
            CLOCK.tick(FPS)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    self.running = False

            if max(self.score_player, self.score_ai) < WINNING_SCORE:
                self.handle_player_input()
                self.handle_ai()
                self.ball.move()
                self.handle_collisions()
                self.handle_scoring()

            self.draw()

        pygame.quit()
        sys.exit()


# ---------------------------------------------------------------------------
# 5. ENTRY POINT
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    game = PongGame()
    game.run()
