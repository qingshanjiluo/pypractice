# tiny_tetris_desktop.py  (修正版)
import pygame, sys, random

pygame.init()
pygame.display.set_caption("迷你俄罗斯方块")

# ============ 参数 ============
WINDOW_W, WINDOW_H = 360, 640
screen = pygame.display.set_mode((WINDOW_W, WINDOW_H))

COLS, ROWS = 10, 20
CELL = WINDOW_W // COLS
MARGIN = 10
FPS = 60

COLORS = [(0,240,240),(240,240,0),(160,0,240),(0,240,0),
          (240,0,0),(0,0,240),(240,160,0)]
SHAPES = [
    [[1,1,1,1]],
    [[1,1],[1,1]],
    [[0,1,0],[1,1,1]],
    [[0,1,1],[1,1,0]],
    [[1,1,0],[0,1,1]],
    [[1,0,0],[1,1,1]],
    [[0,0,1],[1,1,1]]
]

def new_piece():
    idx = random.randrange(len(SHAPES))
    shape = SHAPES[idx]
    color = COLORS[idx]
    return Piece(shape, color)

class Piece:
    def __init__(self, shape, color):
        self.shape = shape
        self.color = color
        self.x = COLS//2 - len(shape[0])//2
        self.y = 0
    def rotated(self):
        rows, cols = len(self.shape), len(self.shape[0])
        rot = [[0]*rows for _ in range(cols)]
        for r in range(rows):
            for c in range(cols):
                rot[c][rows-1-r] = self.shape[r][c]
        return rot

class Game:
    def __init__(self):
        self.board = [[0]*COLS for _ in range(ROWS)]
        self.current = new_piece()
        self.next = new_piece()
        self.score = self.level = self.lines = 0
        self.drop_timer = 0
        self.drop_speed = 500
        self.speed_slider = 5
        self.font = pygame.font.SysFont("consolas", 24)
        self.small_font = pygame.font.SysFont("consolas", 18)

        # 棋盘定位
        self.board_left = (WINDOW_W - COLS * CELL) // 2
        self.board_top  = 70 + MARGIN
        self.board_rect = pygame.Rect(
            self.board_left, self.board_top,
            COLS * CELL, ROWS * CELL
        )

        # 下一方块预览
        self.next_size = 90
        self.next_rect = pygame.Rect(
            WINDOW_W - self.next_size - MARGIN,
            self.board_top + 10,
            self.next_size, self.next_size
        )

        # 速度滑块
        slider_w = 200
        self.slider_rect = pygame.Rect(
            (WINDOW_W - slider_w)//2, 560, slider_w, 20
        )
        self.knob_w = 20

        # 按钮
        btn_w = 60
        y = 590
        self.buttons = {
            "left":  pygame.Rect(15, y, btn_w, 40),
            "right": pygame.Rect(80, y, btn_w, 40),
            "rot":   pygame.Rect(145, y, btn_w, 40),
            "down":  pygame.Rect(210, y, btn_w, 40),
            "drop":  pygame.Rect(275, y, btn_w, 40)
        }

    # ---------- 绘制 ----------
    def draw_cell(self, x, y, color):
        rect = pygame.Rect(
            self.board_left + x * CELL + 1,
            self.board_top  + y * CELL + 1,
            CELL - 2, CELL - 2
        )
        pygame.draw.rect(screen, color, rect)

    def draw_grid(self):
        # 网格线
        for x in range(COLS + 1):
            pygame.draw.line(
                screen, (60,60,60),
                (self.board_left + x * CELL, self.board_top),
                (self.board_left + x * CELL, self.board_top + ROWS * CELL)
            )
        for y in range(ROWS + 1):
            pygame.draw.line(
                screen, (60,60,60),
                (self.board_left, self.board_top + y * CELL),
                (self.board_left + COLS * CELL, self.board_top + y * CELL)
            )

    def draw(self):
        screen.fill((30,30,50))

        # 顶部信息
        pygame.draw.rect(screen, (20,20,30), (0,0,WINDOW_W,70))
        info = f"分数:{self.score}  等级:{self.level}  行:{self.lines}"
        img = self.font.render(info, True, (220,220,220))
        screen.blit(img, (10, (70-img.get_height())//2))

        # 棋盘 + 已落方块
        self.draw_grid()
        for y in range(ROWS):
            for x in range(COLS):
                if self.board[y][x]:
                    self.draw_cell(x, y, self.board[y][x])

        # 当前方块
        for dy, row in enumerate(self.current.shape):
            for dx, val in enumerate(row):
                if val:
                    px = self.current.x + dx
                    py = self.current.y + dy
                    if 0 <= px < COLS and 0 <= py < ROWS:
                        self.draw_cell(px, py, self.current.color)

        # 下一方块
        pygame.draw.rect(screen, (0,0,0), self.next_rect)
        shape = self.next.shape
        for dy, row in enumerate(shape):
            for dx, val in enumerate(row):
                if val:
                    pygame.draw.rect(
                        screen, self.next.color,
                        (self.next_rect.x + dx*18 + 5,
                         self.next_rect.y + dy*18 + 5, 16, 16)
                    )

        # 速度滑块
        pygame.draw.rect(screen,(100,100,100),self.slider_rect,border_radius=3)
        knob_x = self.slider_rect.x + (self.speed_slider-1)/9*(self.slider_rect.w-self.knob_w)
        knob = pygame.Rect(knob_x, self.slider_rect.y, self.knob_w, self.slider_rect.h)
        pygame.draw.rect(screen,(0,240,240),knob,border_radius=3)

        # 按钮
        names = ["←","→","↻","↓","⇩"]
        for name, rect in zip(names, self.buttons.values()):
            pygame.draw.rect(screen,(70,70,70),rect,border_radius=5)
            img = self.font.render(name, True,(255,255,255))
            screen.blit(img, (rect.centerx-img.get_width()//2,
                              rect.centery-img.get_height()//2))

    # ---------- 逻辑 ----------
    def valid(self, piece, dx, dy, shape=None):
        shape = shape or piece.shape
        for y, row in enumerate(shape):
            for x, val in enumerate(row):
                if val:
                    nx, ny = piece.x + x + dx, piece.y + y + dy
                    if nx < 0 or nx >= COLS or ny >= ROWS:
                        return False
                    if ny >= 0 and self.board[ny][nx]:
                        return False
        return True

    def rotate(self):
        rot = self.current.rotated()
        if self.valid(self.current, 0, 0, rot):
            self.current.shape = rot

    def move(self, dx, dy):
        if self.valid(self.current, dx, dy):
            self.current.x += dx
            self.current.y += dy
            return True
        return False

    def hard_drop(self):
        while self.move(0, 1):
            pass
        self.lock()

    def lock(self):
        for dy, row in enumerate(self.current.shape):
            for dx, val in enumerate(row):
                if val:
                    y = self.current.y + dy
                    if y >= 0:
                        self.board[y][self.current.x + dx] = self.current.color
        lines_cleared = 0
        y = ROWS - 1
        while y >= 0:
            if all(self.board[y]):
                del self.board[y]
                self.board.insert(0, [0]*COLS)
                lines_cleared += 1
            else:
                y -= 1
        if lines_cleared:
            self.lines += lines_cleared
            self.score += [0,100,300,500,800][lines_cleared] * self.level
            self.level = self.lines // 10 + 1
        self.current = self.next
        self.next = new_piece()
        if not self.valid(self.current, 0, 0):
            self.__init__()   # 简单重启

    def update_speed(self):
        self.drop_speed = max(50, 1100 - (self.level-1)*100 - (self.speed_slider-1)*100)

    def handle_events(self):
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            elif ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_LEFT:  self.move(-1, 0)
                elif ev.key == pygame.K_RIGHT: self.move(1, 0)
                elif ev.key == pygame.K_UP:    self.rotate()
                elif ev.key == pygame.K_DOWN:  self.move(0, 1)
                elif ev.key == pygame.K_SPACE: self.hard_drop()
            elif ev.type == pygame.MOUSEBUTTONDOWN:
                pos = pygame.mouse.get_pos()
                for key, rect in self.buttons.items():
                    if rect.collidepoint(pos):
                        if key == "left":  self.move(-1, 0)
                        elif key == "right": self.move(1, 0)
                        elif key == "rot":   self.rotate()
                        elif key == "down":  self.move(0, 1)
                        elif key == "drop":  self.hard_drop()
                if self.slider_rect.collidepoint(pos):
                    rel = (pos[0] - self.slider_rect.x) / self.slider_rect.w
                    self.speed_slider = max(1, min(10, int(rel * 9 + 1.5)))
                    self.update_speed()

    def run(self):
        clock = pygame.time.Clock()
        while True:
            self.handle_events()
            now = pygame.time.get_ticks()
            if now - self.drop_timer > self.drop_speed:
                if not self.move(0, 1):
                    self.lock()
                self.drop_timer = now
            self.draw()
            pygame.display.flip()
            clock.tick(60)

if __name__ == "__main__":
    Game().run()
