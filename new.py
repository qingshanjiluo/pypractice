import pygame
import random
import math
import sys
import time
from enum import Enum

# 初始化pygame
pygame.init()

# 定义颜色和常量
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
PURPLE = (128, 0, 128)
ORANGE = (255, 165, 0)
CYAN = (0, 255, 255)

# 地图尺寸
WORLD_WIDTH, WORLD_HEIGHT = 3000, 2000
SCREEN_WIDTH, SCREEN_HEIGHT = 1200, 800

CELL_SIZE = 20
BOUNDARY_WIDTH = 10
PLAYER_SIZE = 20
FPS = 60

# 游戏状态枚举
class GameState(Enum):
    START = 0
    PLAYING = 1
    PAUSED = 2
    GAME_OVER = 3

# 死亡原因枚举
class DeathReason(Enum):
    BOUNDARY = "撞到边界"
    SELF = "撞到自己"
    AI = "被AI蛇吃掉"
    UNKNOWN = "未知原因"

# 初始化屏幕
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Snake Battle")
font_large = pygame.font.SysFont('Arial', 72)
font_medium = pygame.font.SysFont('Arial', 48)
font_small = pygame.font.SysFont('Arial', 36)

# 开始界面
def start_screen():
    name_input = ''
    input_active = True
    
    while input_active:
        screen.fill(WHITE)
        
        # 绘制标题
        title = font_large.render('Snake Battle', True, BLACK)
        screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, SCREEN_HEIGHT//4))
        
        # 绘制输入提示
        prompt = font_medium.render('Enter your name:', True, BLACK)
        screen.blit(prompt, (SCREEN_WIDTH//2 - prompt.get_width()//2, SCREEN_HEIGHT//2 - 50))
        
        # 绘制输入框
        pygame.draw.rect(screen, BLACK, (SCREEN_WIDTH//2 - 150, SCREEN_HEIGHT//2, 300, 50), 2)
        text = font_medium.render(name_input, True, BLACK)
        screen.blit(text, (SCREEN_WIDTH//2 - text.get_width()//2, SCREEN_HEIGHT//2 + 5))
        
        # 绘制开始提示
        start_hint = font_small.render('Press ENTER to start', True, BLACK)
        screen.blit(start_hint, (SCREEN_WIDTH//2 - start_hint.get_width()//2, SCREEN_HEIGHT//2 + 80))
        
        # 绘制操作说明
        controls = [
            "Controls:",
            "A/D (Hold) - Turn Left/Right",
            "SPACE - Boost (Costs 2 energy)",
            "P - Pause Game",
            "ESC - Quit",
            "",
            "Game Features:",
            "- Larger world map (3000x2000)",
            "- Smooth camera following",
            "- Clear death reasons"
        ]
        
        for i, line in enumerate(controls):
            ctrl_text = font_small.render(line, True, BLACK)
            screen.blit(ctrl_text, (SCREEN_WIDTH//2 - ctrl_text.get_width()//2, SCREEN_HEIGHT//2 + 150 + i*30))
        
        pygame.display.update()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN and name_input.strip() != '':
                    input_active = False
                elif event.key == pygame.K_BACKSPACE:
                    name_input = name_input[:-1]
                elif event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                else:
                    if len(name_input) < 15:
                        name_input += event.unicode
    
    return name_input.strip()

# 游戏结束界面
def game_over_screen(score, player_name, death_reason):
    game_over = True
    
    while game_over:
        screen.fill(WHITE)
        
        # 绘制游戏结束标题
        title = font_large.render('GAME OVER', True, RED)
        screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, SCREEN_HEIGHT//4))
        
        # 绘制玩家名称
        name_text = font_medium.render(f"Player: {player_name}", True, BLACK)
        screen.blit(name_text, (SCREEN_WIDTH//2 - name_text.get_width()//2, SCREEN_HEIGHT//2 - 80))
        
        # 绘制分数
        score_text = font_medium.render(f"Score: {score}", True, BLACK)
        screen.blit(score_text, (SCREEN_WIDTH//2 - score_text.get_width()//2, SCREEN_HEIGHT//2 - 30))
        
        # 绘制死亡原因
        reason_text = font_medium.render(f"Reason: {death_reason.value}", True, RED)
        screen.blit(reason_text, (SCREEN_WIDTH//2 - reason_text.get_width()//2, SCREEN_HEIGHT//2 + 20))
        
        # 绘制重新开始提示
        restart_text = font_small.render('Press R to restart or ESC to quit', True, BLACK)
        screen.blit(restart_text, (SCREEN_WIDTH//2 - restart_text.get_width()//2, SCREEN_HEIGHT//2 + 100))
        
        pygame.display.update()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    return True  # 重新开始
                elif event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
    
    return False

# 暂停界面
def pause_screen():
    paused = True
    
    while paused:
        screen.fill(WHITE)
        
        # 绘制暂停标题
        title = font_large.render('PAUSED', True, BLUE)
        screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, SCREEN_HEIGHT//3))
        
        # 绘制继续提示
        continue_text = font_medium.render('Press P to continue', True, BLACK)
        screen.blit(continue_text, (SCREEN_WIDTH//2 - continue_text.get_width()//2, SCREEN_HEIGHT//2))
        
        # 绘制退出提示
        quit_text = font_medium.render('Press ESC to quit', True, BLACK)
        screen.blit(quit_text, (SCREEN_WIDTH//2 - quit_text.get_width()//2, SCREEN_HEIGHT//2 + 80))
        
        pygame.display.update()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_p:
                    paused = False
                elif event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
    
    return

# 摄像机类 - 改进版
class Camera:
    def __init__(self, width, height):
        self.camera = pygame.Rect(0, 0, width, height)
        self.width = width
        self.height = height
        self.shake_intensity = 0
        self.shake_duration = 0
    
    def apply(self, pos):
        x, y = pos
        # 添加抖动效果
        shake_x = 0
        shake_y = 0
        if self.shake_duration > 0:
            shake_x = random.randint(-self.shake_intensity, self.shake_intensity)
            shake_y = random.randint(-self.shake_intensity, self.shake_intensity)
            self.shake_duration -= 1
        
        return (x - self.camera.x + shake_x, y - self.camera.y + shake_y)
    
    def update(self, target):
        # 确保目标始终在屏幕中央
        x = -target[0] + SCREEN_WIDTH // 2
        y = -target[1] + SCREEN_HEIGHT // 2
        
        # 限制摄像机不超出世界边界
        x = min(0, x)  # 左边界
        y = min(0, y)  # 上边界
        x = max(SCREEN_WIDTH - WORLD_WIDTH, x)  # 右边界
        y = max(SCREEN_HEIGHT - WORLD_HEIGHT, y)  # 下边界
        
        # 平滑移动
        self.camera.x += (x - self.camera.x) * 0.1
        self.camera.y += (y - self.camera.y) * 0.1
    
    def shake(self, intensity, duration):
        self.shake_intensity = intensity
        self.shake_duration = duration

# 蛇类 - 改进版
class Snake:
    def __init__(self, x, y, name, color):
        self.positions = [(x, y)]
        self.direction = random.randint(0, 360)
        self.grow = False
        self.grow_amount = 0  # 需要增长的长度
        self.energy = 100
        self.name = name
        self.color = color
        self.thickness = CELL_SIZE
        self.has_shield = False
        self.shield_timer = 0
        self.magnet_range = 0
        self.magnet_timer = 0
        self.score = 0
        self.speed = 3
        self.boosted = False
        self.boost_timer = 0
        self.alive = True
        self.turn_speed = 3
        self.turn_left = False
        self.turn_right = False
        self.death_reason = DeathReason.UNKNOWN

    def update(self):
        if not self.alive:
            return
            
        head_x, head_y = self.positions[0]
        
        # 处理转向
        if self.turn_left:
            self.direction -= self.turn_speed
        if self.turn_right:
            self.direction += self.turn_speed
        self.direction %= 360
        
        # 计算新的头部位置
        dx = math.cos(math.radians(self.direction)) * self.speed
        dy = math.sin(math.radians(self.direction)) * self.speed
        new_head = (head_x + dx, head_y + dy)
        
        # 检查碰撞
        if not self.has_shield:
            # 检查边界碰撞
            if (new_head[0] < BOUNDARY_WIDTH or new_head[0] > WORLD_WIDTH - BOUNDARY_WIDTH or
                new_head[1] < BOUNDARY_WIDTH or new_head[1] > WORLD_HEIGHT - BOUNDARY_WIDTH):
                self.alive = False
                self.death_reason = DeathReason.BOUNDARY
                return
            
            # 检查自身碰撞 - 优化后的碰撞检测
            for i, pos in enumerate(self.positions[1:]):
                # 使用距离平方提高性能
                dist_sq = (new_head[0] - pos[0])**2 + (new_head[1] - pos[1])**2
                if dist_sq < (self.thickness // 2)**2:
                    self.alive = False
                    self.death_reason = DeathReason.SELF
                    return
        
        # 更新位置
        self.positions.insert(0, new_head)
        
        # 处理增长
        if self.grow_amount > 0:
            self.grow_amount -= 1
        else:
            if len(self.positions) > 1:
                self.positions.pop()
        
        # 更新特殊效果计时器
        if self.has_shield:
            self.shield_timer -= 1
            if self.shield_timer <= 0:
                self.has_shield = False
        
        if self.magnet_range > 0:
            self.magnet_timer -= 1
            if self.magnet_timer <= 0:
                self.magnet_range = 0
        
        if self.boosted:
            self.boost_timer -= 1
            if self.boost_timer <= 0:
                self.speed = 3
                self.boosted = False

    def draw(self, surface, camera):
        if not self.alive:
            return
            
        for i, pos in enumerate(self.positions):
            screen_pos = camera.apply(pos)
            
            # 绘制蛇头
            if i == 0:
                points = []
                angle = math.radians(self.direction)
                points.append(screen_pos)
                points.append((screen_pos[0] + math.cos(angle + 120) * self.thickness, 
                              screen_pos[1] + math.sin(angle + 120) * self.thickness))
                points.append((screen_pos[0] + math.cos(angle - 120) * self.thickness, 
                              screen_pos[1] + math.sin(angle - 120) * self.thickness))
                pygame.draw.polygon(surface, self.color, points)
                
                # 绘制眼睛
                eye_size = self.thickness // 5
                eye_offset = self.thickness // 3
                eye1_pos = (screen_pos[0] + math.cos(angle) * eye_offset, 
                           screen_pos[1] + math.sin(angle) * eye_offset)
                eye2_pos = (screen_pos[0] + math.cos(angle + math.pi/4) * eye_offset, 
                           screen_pos[1] + math.sin(angle + math.pi/4) * eye_offset)
                pygame.draw.circle(surface, BLACK, eye1_pos, eye_size)
                pygame.draw.circle(surface, BLACK, eye2_pos, eye_size)
            # 绘制蛇身
            else:
                pygame.draw.circle(surface, self.color, screen_pos, self.thickness//2)
        
        # 绘制护盾效果
        if self.has_shield:
            screen_pos = camera.apply(self.positions[0])
            pygame.draw.circle(surface, BLUE, screen_pos, self.thickness + 5, 2)
        
        # 绘制磁铁效果
        if self.magnet_range > 0:
            screen_pos = camera.apply(self.positions[0])
            pygame.draw.circle(surface, PURPLE, screen_pos, self.magnet_range, 1)

# AI蛇类 - 改进版
class AISnake(Snake):
    def __init__(self, x, y):
        colors = [RED, YELLOW, PURPLE, ORANGE, CYAN]
        super().__init__(x, y, "AI", random.choice(colors))
        self.energy = random.randint(50, 200)
        self.target_direction = self.direction
        self.direction_change_timer = 0
        self.target = None
        self.target_type = None
        self.avoid_timer = 0
        self.speed = 2
        self.attack_range = 150
        self.attack_cooldown = 0

    def update(self, player_snake, foods):
        if not self.alive:
            return
            
        head_x, head_y = self.positions[0]
        
        # 攻击冷却
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
        
        # 检查是否接近边界
        near_boundary = (
            head_x < BOUNDARY_WIDTH + 100 or 
            head_x > WORLD_WIDTH - BOUNDARY_WIDTH - 100 or
            head_y < BOUNDARY_WIDTH + 100 or 
            head_y > WORLD_HEIGHT - BOUNDARY_WIDTH - 100
        )
        
        # 检查是否接近玩家
        player_head = player_snake.positions[0]
        distance_to_player = math.sqrt((head_x - player_head[0])**2 + (head_y - player_head[1])**2)
        
        # AI决策逻辑
        if self.avoid_timer > 0:
            self.avoid_timer -= 1
            self.target_type = 'avoid'
        elif near_boundary:
            # 远离边界
            self.target_type = 'avoid'
            self.avoid_timer = 60
        elif distance_to_player < self.attack_range and len(self.positions) > len(player_snake.positions) * 0.8:
            # 追逐玩家
            self.target = player_head
            self.target_type = 'player'
            
            # 尝试攻击玩家
            if distance_to_player < self.thickness * 2 and self.attack_cooldown == 0:
                player_snake.alive = False
                player_snake.death_reason = DeathReason.AI
                self.attack_cooldown = 120
        else:
            # 寻找食物
            self.target_type = 'food'
            
            # 找到最近的食物
            closest_food = None
            min_distance = float('inf')
            
            for food in foods:
                distance = math.sqrt((head_x - food.position[0])**2 + (head_y - food.position[1])**2)
                if distance < min_distance:
                    min_distance = distance
                    closest_food = food
            
            self.target = closest_food.position if closest_food else None
        
        # 根据目标类型调整方向
        if self.target_type == 'avoid':
            # 远离边界或危险
            if head_x < WORLD_WIDTH / 2:
                target_x, target_y = WORLD_WIDTH - 100, WORLD_HEIGHT / 2
            else:
                target_x, target_y = 100, WORLD_HEIGHT / 2
        elif self.target and self.target_type in ['food', 'player']:
            target_x, target_y = self.target
        else:
            # 随机移动
            target_x, target_y = head_x + random.randint(-100, 100), head_y + random.randint(-100, 100)
        
        # 计算目标方向
        dx = target_x - head_x
        dy = target_y - head_y
        
        if dx != 0 or dy != 0:
            target_angle = math.degrees(math.atan2(dy, dx))
            
            # 平滑转向
            angle_diff = (target_angle - self.direction) % 360
            if angle_diff > 180:
                angle_diff -= 360
            
            max_turn = 2
            if angle_diff > max_turn:
                self.direction = (self.direction + max_turn) % 360
            elif angle_diff < -max_turn:
                self.direction = (self.direction - max_turn) % 360
            else:
                self.direction = target_angle
        
        # 随机小幅转向增加自然感
        if random.random() < 0.1:
            self.direction += random.uniform(-5, 5)
            self.direction %= 360
        
        # AI偶尔加速
        if self.energy > 10 and random.random() < 0.05:
            self.speed = 5
            self.boosted = True
            self.boost_timer = 30
            self.energy -= 2
        
        # 调用父类更新
        super().update()

# 食物类
class Food:
    def __init__(self, is_big=False, is_magnet=False, is_shield=False, is_boost=False):
        # 确保食物生成在边界内
        self.position = (
            random.randint(BOUNDARY_WIDTH + 30, WORLD_WIDTH - BOUNDARY_WIDTH - 30),
            random.randint(BOUNDARY_WIDTH + 30, WORLD_HEIGHT - BOUNDARY_WIDTH - 30)
        )
        self.is_big = is_big
        self.is_magnet = is_magnet
        self.is_shield = is_shield
        self.is_boost = is_boost
        self.radius = CELL_SIZE * 1.5 if is_big else CELL_SIZE
        self.color = GREEN
        
        if self.is_big:
            self.color = YELLOW
            self.radius = CELL_SIZE * 2
        elif self.is_magnet:
            self.color = PURPLE
        elif self.is_shield:
            self.color = BLUE
        elif self.is_boost:
            self.color = RED

    def draw(self, surface, camera):
        screen_pos = camera.apply(self.position)
        pygame.draw.circle(surface, self.color, screen_pos, self.radius)
        
        # 为特殊食物添加效果
        if self.is_big:
            pygame.draw.circle(surface, YELLOW, screen_pos, self.radius + 3, 2)
        elif self.is_magnet:
            pygame.draw.circle(surface, WHITE, screen_pos, self.radius + 2, 2)
        elif self.is_shield:
            pygame.draw.circle(surface, BLUE, screen_pos, self.radius + 2, 2)
        elif self.is_boost:
            pygame.draw.circle(surface, RED, screen_pos, self.radius + 2, 2)

# 主游戏循环
def main():
    player_name = start_screen()
    game_state = GameState.PLAYING
    
    while True:
        # 初始化游戏对象
        player_snake = Snake(WORLD_WIDTH // 2, WORLD_HEIGHT // 2, player_name, GREEN)
        camera = Camera(SCREEN_WIDTH, SCREEN_HEIGHT)
        ai_snakes = [
            AISnake(random.randint(100, WORLD_WIDTH-100), random.randint(100, WORLD_HEIGHT-100)) 
            for _ in range(5)
        ]
        foods = [Food(random.random() < 0.1, 
                      random.random() < 0.05, 
                      random.random() < 0.05,
                      random.random() < 0.05) 
                for _ in range(50)]
        
        clock = pygame.time.Clock()
        last_food_spawn = time.time()
        game_state = GameState.PLAYING
        key_state = {'left': False, 'right': False}
        
        while game_state == GameState.PLAYING:
            # 事件处理
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_a:
                        key_state['left'] = True
                    elif event.key == pygame.K_d:
                        key_state['right'] = True
                    elif event.key == pygame.K_SPACE and player_snake.energy >= 2:
                        player_snake.speed = 6
                        player_snake.boosted = True
                        player_snake.boost_timer = 30
                        player_snake.energy -= 2
                        camera.shake(3, 10)
                    elif event.key == pygame.K_p:
                        game_state = GameState.PAUSED
                    elif event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        sys.exit()
                if event.type == pygame.KEYUP:
                    if event.key == pygame.K_a:
                        key_state['left'] = False
                    elif event.key == pygame.K_d:
                        key_state['right'] = False
            
            # 应用持续转向
            player_snake.turn_left = key_state['left']
            player_snake.turn_right = key_state['right']
            
            # 更新游戏对象
            player_snake.update()
            
            # 检查玩家是否死亡
            if not player_snake.alive:
                camera.shake(10, 20)
                game_state = GameState.GAME_OVER
                break
            
            # 更新摄像机位置
            camera.update(player_snake.positions[0])
            
            # 更新AI蛇
            for ai in ai_snakes:
                ai.update(player_snake, foods)
            
            # 生成新食物
            current_time = time.time()
            if current_time - last_food_spawn > 5 and len(foods) < 80:
                foods.append(Food(random.random() < 0.1, 
                                  random.random() < 0.05, 
                                  random.random() < 0.05,
                                  random.random() < 0.05))
                last_food_spawn = current_time
            
            # 检查玩家吃食物
            for food in foods[:]:
                # 使用距离平方提高性能
                dist_sq = (player_snake.positions[0][0] - food.position[0])**2 + \
                          (player_snake.positions[0][1] - food.position[1])**2
                
                if dist_sq < (player_snake.thickness // 2 + food.radius)**2:
                    if food.is_magnet:
                        player_snake.magnet_range = 150
                        player_snake.magnet_timer = 300
                    elif food.is_shield:
                        player_snake.has_shield = True
                        player_snake.shield_timer = 300
                    elif food.is_boost:
                        player_snake.energy += 10
                    
                    # 根据食物类型增加长度
                    if food.is_big:
                        player_snake.grow_amount += 5  # 大食物增加5节
                        player_snake.score += 3
                        player_snake.energy += 5
                    else:
                        player_snake.grow_amount += 2  # 普通食物增加2节
                        player_snake.score += 1
                        player_snake.energy += 2
                    
                    foods.remove(food)
            
            # 检查AI吃食物
            for ai in ai_snakes:
                if not ai.alive:
                    continue
                    
                for food in foods[:]:
                    dist_sq = (ai.positions[0][0] - food.position[0])**2 + \
                              (ai.positions[0][1] - food.position[1])**2
                    
                    if dist_sq < (ai.thickness // 2 + food.radius)**2:
                        ai.grow_amount += 2 if food.is_big else 1
                        if food.is_big:
                            ai.score += 3
                            ai.energy += 5
                        else:
                            ai.score += 1
                            ai.energy += 2
                        
                        foods.remove(food)
            
            # 磁铁效果 - 吸引食物
            if player_snake.magnet_range > 0:
                for food in foods:
                    dist_sq = (player_snake.positions[0][0] - food.position[0])**2 + \
                              (player_snake.positions[0][1] - food.position[1])**2
                    
                    if dist_sq < player_snake.magnet_range**2:
                        dx = player_snake.positions[0][0] - food.position[0]
                        dy = player_snake.positions[0][1] - food.position[1]
                        dist = max(0.1, math.sqrt(dx*dx + dy*dy))
                        food.position = (
                            food.position[0] + dx/dist * 3,
                            food.position[1] + dy/dist * 3
                        )
            
            # 绘制游戏
            screen.fill(WHITE)
            
            # 绘制边界
            pygame.draw.rect(screen, BLACK, (0, 0, WORLD_WIDTH, WORLD_HEIGHT), BOUNDARY_WIDTH)
            
            # 绘制食物
            for food in foods:
                food.draw(screen, camera)
            
            # 绘制蛇
            player_snake.draw(screen, camera)
            for ai in ai_snakes:
                if ai.alive:
                    ai.draw(screen, camera)
            
            # 绘制UI
            # 绘制分数
            score_text = font_small.render(f"Score: {player_snake.score}", True, BLACK)
            screen.blit(score_text, (20, 20))
            
            # 绘制能量条
            pygame.draw.rect(screen, BLACK, (20, 60, 104, 24), 2)
            energy_width = max(0, min(100, player_snake.energy))
            pygame.draw.rect(screen, GREEN, (22, 62, energy_width, 20))
            energy_text = font_small.render(f"Energy: {int(player_snake.energy)}", True, BLACK)
            screen.blit(energy_text, (130, 60))
            
            # 绘制特殊状态
            status_y = 100
            if player_snake.has_shield:
                shield_text = font_small.render("Shield Active", True, BLUE)
                screen.blit(shield_text, (20, status_y))
                status_y += 30
            
            if player_snake.magnet_range > 0:
                magnet_text = font_small.render("Magnet Active", True, PURPLE)
                screen.blit(magnet_text, (20, status_y))
                status_y += 30
            
            if player_snake.boosted:
                boost_text = font_small.render("Boost Active", True, RED)
                screen.blit(boost_text, (20, status_y))
            
            # 绘制玩家名称
            name_text = font_small.render(f"Player: {player_name}", True, BLACK)
            screen.blit(name_text, (SCREEN_WIDTH - name_text.get_width() - 20, 20))
            
            # 绘制小地图
            mini_map_rect = pygame.Rect(SCREEN_WIDTH - 150, SCREEN_HEIGHT - 150, 140, 140)
            pygame.draw.rect(screen, BLACK, mini_map_rect, 2)
            
            # 计算小地图比例
            map_scale_x = 140 / WORLD_WIDTH
            map_scale_y = 140 / WORLD_HEIGHT
            
            # 绘制玩家位置
            player_pos_x = SCREEN_WIDTH - 150 + int(player_snake.positions[0][0] * map_scale_x)
            player_pos_y = SCREEN_HEIGHT - 150 + int(player_snake.positions[0][1] * map_scale_y)
            pygame.draw.circle(screen, GREEN, (player_pos_x, player_pos_y), 3)
            
            # 绘制AI位置
            for ai in ai_snakes:
                if ai.alive:
                    ai_pos_x = SCREEN_WIDTH - 150 + int(ai.positions[0][0] * map_scale_x)
                    ai_pos_y = SCREEN_HEIGHT - 150 + int(ai.positions[0][1] * map_scale_y)
                    pygame.draw.circle(screen, ai.color, (ai_pos_x, ai_pos_y), 2)
            
            # 绘制食物位置
            for food in foods:
                food_pos_x = SCREEN_WIDTH - 150 + int(food.position[0] * map_scale_x)
                food_pos_y = SCREEN_HEIGHT - 150 + int(food.position[1] * map_scale_y)
                pygame.draw.circle(screen, food.color, (food_pos_x, food_pos_y), 1)
            
            pygame.display.update()
            clock.tick(FPS)
        
        # 暂停状态
        if game_state == GameState.PAUSED:
            pause_screen()
            game_state = GameState.PLAYING
        
        # 游戏结束状态
        if game_state == GameState.GAME_OVER:
            if not game_over_screen(player_snake.score, player_name, player_snake.death_reason):
                return

if __name__ == "__main__":
    main()
