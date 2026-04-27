"""
背景模块
包含游戏背景的相关类：海洋背景、水草、气泡等
"""
import pygame
import random
import math
from constants import (
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    OCEAN_COLORS,
    SCROLL_SPEED,
    SEAGRASS_COUNT,
    BUBBLE_COUNT,
    BUBBLE_SPAWN_INTERVAL,
    SEAGREEN,
    LIGHT_BLUE,
)


class Seaweed:
    """水草类"""
    
    def __init__(self, x, y, height=None):
        """
        初始化水草
        :param x: X坐标（底部）
        :param y: Y坐标（底部）
        :param height: 高度，为None时随机生成
        """
        self.x = x
        self.y = y
        
        # 随机高度
        if height is None:
            self.height = random.randint(60, 150)
        else:
            self.height = height
            
        # 随机宽度
        self.width = random.randint(8, 15)
        
        # 动画参数
        self.sway_offset = random.random() * math.pi * 2
        self.sway_speed = random.random() * 0.003 + 0.001
        self.sway_amount = random.randint(10, 25)
        
        # 颜色（从几种绿色中选择）
        green_shades = [
            (34, 139, 34),   # forest green
            (46, 139, 87),   # sea green
            (60, 179, 113),  # medium sea green
            (85, 107, 47),   # dark olive green
        ]
        self.color = random.choice(green_shades)
        
    def update(self, dt):
        """
        更新水草（动画效果）
        :param dt: 时间增量（毫秒）
        """
        self.sway_offset += self.sway_speed * dt
        
    def draw(self, surface):
        """
        绘制水草
        :param surface: 绘制表面
        """
        # 计算当前摆动偏移
        sway = math.sin(self.sway_offset) * self.sway_amount
        
        # 定义水草的点（从底部到顶部）
        # 使用贝塞尔曲线效果，通过多个点实现弯曲
        points = []
        segments = 5
        
        for i in range(segments + 1):
            progress = i / segments
            # 越往上摆动越大
            segment_sway = sway * progress
            # 添加一些随机波动
            wave = math.sin(self.sway_offset + progress * 2) * 3
            
            px = self.x + segment_sway + wave
            py = self.y - self.height * progress
            points.append((int(px), int(py)))
            
        # 绘制水草主体（多边形）
        # 为了绘制有宽度的水草，我们需要创建左右两条边
        left_points = []
        right_points = []
        
        for i, (px, py) in enumerate(points):
            # 计算法线方向（垂直于水草方向）
            if i < len(points) - 1:
                next_px, next_py = points[i + 1]
                dx = next_px - px
                dy = next_py - py
                length = math.sqrt(dx * dx + dy * dy) or 1
                # 法线（向右）
                nx = -dy / length
                ny = dx / length
            else:
                # 最后一点使用前一点的法线
                nx, ny = 0, 1 if left_points else -1
                
            # 宽度随高度变化（底部宽，顶部窄）
            progress = i / segments
            current_width = self.width * (1 - progress * 0.5)
            
            left_points.append((
                int(px - nx * current_width / 2),
                int(py - ny * current_width / 2)
            ))
            right_points.insert(0, (
                int(px + nx * current_width / 2),
                int(py + ny * current_width / 2)
            ))
            
        # 合并点并绘制
        all_points = left_points + right_points
        
        # 绘制主体
        if len(all_points) >= 3:
            pygame.draw.polygon(surface, self.color, all_points)
            
            # 绘制边缘高光
            # 简化处理：只绘制顶部和边缘的高光
            highlight_color = tuple(min(255, c + 30) for c in self.color)
            pygame.draw.lines(surface, highlight_color, False, left_points, 1)


class Bubble:
    """气泡类"""
    
    def __init__(self, x=None, y=None, size=None, speed=None):
        """
        初始化气泡
        :param x: X坐标，为None时随机生成
        :param y: Y坐标，为None时从屏幕底部生成
        :param size: 气泡大小，为None时随机生成
        :param speed: 上升速度，为None时随机生成
        """
        # 随机位置
        if x is None:
            self.x = random.randint(0, SCREEN_WIDTH)
        else:
            self.x = x
            
        if y is None:
            self.y = SCREEN_HEIGHT + 10
        else:
            self.y = y
            
        # 随机大小
        if size is None:
            self.size = random.randint(3, 10)
        else:
            self.size = size
            
        # 随机速度（小气泡上升快）
        if speed is None:
            self.speed = random.uniform(0.5, 1.5) * (15 / self.size)
        else:
            self.speed = speed
            
        # 水平摆动参数
        self.wobble_offset = random.random() * math.pi * 2
        self.wobble_speed = random.uniform(0.002, 0.005)
        self.wobble_amount = random.uniform(5, 15)
        
        # 透明度（小气泡更透明）
        self.alpha = int(100 + (1 - self.size / 10) * 100)
        
    def update(self, dt):
        """
        更新气泡
        :param dt: 时间增量（毫秒）
        """
        # 上升
        move_amount = self.speed * dt / 16.67
        self.y -= move_amount
        
        # 水平摆动
        self.wobble_offset += self.wobble_speed * dt
        wobble = math.sin(self.wobble_offset) * self.wobble_amount * 0.01
        self.x += wobble * dt / 16.67
        
    def is_off_screen(self):
        """
        检查是否已移出屏幕顶部
        :return: 是否在屏幕外
        """
        return self.y < -self.size * 2
        
    def draw(self, surface):
        """
        绘制气泡
        :param surface: 绘制表面
        """
        # 创建半透明表面用于气泡主体
        bubble_surface = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
        bubble_surface = bubble_surface.convert_alpha()
        
        # 绘制气泡主体（使用 RGB 颜色，然后设置整体透明度）
        pygame.draw.circle(
            bubble_surface,
            (200, 230, 255),  # RGB 颜色
            (self.size, self.size),
            self.size
        )
        # 设置整体透明度
        bubble_surface.set_alpha(self.alpha)
        
        # 绘制到主表面
        surface.blit(
            bubble_surface,
            (int(self.x - self.size), int(self.y - self.size))
        )
        
        # 绘制高光（更亮的小圆圈）- 使用单独的 surface
        highlight_size = int(self.size * 0.3)
        if highlight_size > 0:
            highlight_surface = pygame.Surface((highlight_size * 2, highlight_size * 2), pygame.SRCALPHA)
            highlight_surface = highlight_surface.convert_alpha()
            pygame.draw.circle(
                highlight_surface,
                (255, 255, 255),  # RGB 颜色
                (highlight_size, highlight_size),
                highlight_size
            )
            highlight_surface.set_alpha(150)
            
            # 计算高光位置
            highlight_x = self.x - self.size * 0.3
            highlight_y = self.y - self.size * 0.3
            
            surface.blit(
                highlight_surface,
                (int(highlight_x - highlight_size), int(highlight_y - highlight_size))
            )


class Background:
    """游戏背景类"""
    
    def __init__(self):
        """初始化背景"""
        # 海水渐变参数
        self.colors = OCEAN_COLORS
        
        # 滚动参数
        self.scroll_offset = 0
        self.scroll_speed = SCROLL_SPEED
        
        # 水草列表
        self.seaweeds = []
        self._init_seaweeds()
        
        # 气泡列表
        self.bubbles = []
        self.bubble_spawn_timer = 0
        self.bubble_spawn_interval = BUBBLE_SPAWN_INTERVAL
        self._init_bubbles()
        
        # 背景光效（水下光斑）
        self.light_beams = []
        self._init_light_beams()
        
    def _init_seaweeds(self):
        """初始化水草"""
        # 在屏幕底部均匀分布水草
        spacing = SCREEN_WIDTH / (SEAGRASS_COUNT + 1)
        for i in range(SEAGRASS_COUNT):
            x = spacing * (i + 1) + random.randint(-20, 20)
            y = SCREEN_HEIGHT
            self.seaweeds.append(Seaweed(x, y))
            
    def _init_bubbles(self):
        """初始化气泡"""
        # 预先生成一些气泡
        for _ in range(BUBBLE_COUNT):
            bubble = Bubble()
            # 随机分布在屏幕内
            bubble.y = random.randint(0, SCREEN_HEIGHT)
            self.bubbles.append(bubble)
            
    def _init_light_beams(self):
        """初始化水下光斑"""
        for _ in range(5):
            beam = {
                "x": random.randint(0, SCREEN_WIDTH),
                "width": random.randint(30, 80),
                "alpha": random.randint(10, 30),
                "wobble_offset": random.random() * math.pi * 2,
                "wobble_speed": random.uniform(0.001, 0.002),
            }
            self.light_beams.append(beam)
            
    def update(self, dt):
        """
        更新背景
        :param dt: 时间增量（毫秒）
        """
        # 更新滚动偏移
        self.scroll_offset += self.scroll_speed * dt / 16.67
        self.scroll_offset %= 100  # 循环使用
        
        # 更新水草
        for seaweed in self.seaweeds:
            seaweed.update(dt)
            
        # 更新气泡生成
        self.bubble_spawn_timer += dt
        if self.bubble_spawn_timer >= self.bubble_spawn_interval:
            self.bubble_spawn_timer = 0
            if random.random() < 0.3:  # 30%概率生成新气泡
                self.bubbles.append(Bubble())
                
        # 更新气泡
        for bubble in self.bubbles[:]:
            bubble.update(dt)
            if bubble.is_off_screen():
                self.bubbles.remove(bubble)
                
        # 更新光斑摆动
        for beam in self.light_beams:
            beam["wobble_offset"] += beam["wobble_speed"] * dt
            
    def draw(self, surface):
        """
        绘制背景
        :param surface: 绘制表面
        """
        # 绘制海水渐变背景
        self._draw_ocean_gradient(surface)
        
        # 绘制水下光斑
        self._draw_light_beams(surface)
        
        # 绘制水草（在气泡之后？不，水草在底部，气泡在前面）
        # 实际上应该先绘制水草，再绘制气泡，让气泡在水草前面
        for seaweed in self.seaweeds:
            seaweed.draw(surface)
            
        # 绘制气泡
        for bubble in self.bubbles:
            bubble.draw(surface)
            
    def _draw_ocean_gradient(self, surface):
        """
        绘制海洋渐变背景
        :param surface: 绘制表面
        """
        # 从上到下绘制渐变
        height = SCREEN_HEIGHT
        for y in range(height):
            # 计算进度（0 到 1）
            progress = y / height
            
            # 简单的三段渐变
            if progress < 0.3:
                # 顶部：较亮的蓝色
                r = 0
                g = 80 + progress * 100
                b = 120 + progress * 80
            elif progress < 0.7:
                # 中部：逐渐变深
                r = 0
                g = 110 - (progress - 0.3) * 100
                b = 144 - (progress - 0.3) * 100
            else:
                # 底部：深蓝色
                r = 0
                g = 50 - (progress - 0.7) * 80
                b = 80 - (progress - 0.7) * 80
                
            # 限制颜色范围
            r = max(0, min(255, r))
            g = max(0, min(255, g))
            b = max(0, min(255, b))
            
            # 绘制水平线
            pygame.draw.line(surface, (r, g, b), (0, y), (SCREEN_WIDTH, y))
            
    def _draw_light_beams(self, surface):
        """
        绘制水下光斑
        :param surface: 绘制表面
        """
        for beam in self.light_beams:
            # 创建半透明表面
            beam_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            beam_surface = beam_surface.convert_alpha()
            
            # 计算摆动偏移
            wobble = math.sin(beam["wobble_offset"]) * 20
            base_x = beam["x"] + wobble
            
            # 绘制锥形光束（从顶部到底部逐渐变宽）
            points = []
            for i in range(5):
                progress = i / 4
                x = base_x + (progress - 0.5) * beam["width"] * (1 + progress)
                y = SCREEN_HEIGHT * progress
                points.append((int(x), int(y)))
                
            # 关闭多边形
            # 实际上我们需要从左到右绘制
            left_points = []
            right_points = []
            
            for i in range(5):
                progress = i / 4
                current_width = beam["width"] * (1 + progress * 0.5)
                wobble_y = math.sin(beam["wobble_offset"] + progress) * 10
                
                left_x = base_x - current_width / 2 + wobble_y
                right_x = base_x + current_width / 2 + wobble_y
                y = SCREEN_HEIGHT * progress
                
                left_points.append((int(left_x), int(y)))
                right_points.insert(0, (int(right_x), int(y)))
                
            all_points = left_points + right_points
            
            if len(all_points) >= 3:
                # 使用 RGB 颜色绘制，然后设置整体透明度
                pygame.draw.polygon(
                    beam_surface,
                    (255, 255, 200),  # RGB 颜色
                    all_points
                )
                # 设置整体透明度
                beam_surface.set_alpha(beam["alpha"])
                
            # 绘制到主表面
            surface.blit(beam_surface, (0, 0))
            
    def reset(self):
        """重置背景状态"""
        self.scroll_offset = 0
        self.seaweeds.clear()
        self.bubbles.clear()
        self._init_seaweeds()
        self._init_bubbles()
