"""
背景模块
包含游戏背景的相关类：海洋背景、水草、气泡、珊瑚、礁石、沉船等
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
    
    def __init__(self, x, y, height=None, zone_type="shallow"):
        """
        初始化水草
        :param x: X坐标（底部）
        :param y: Y坐标（底部）
        :param height: 高度，为None时随机生成
        :param zone_type: 海域类型，影响水草外观
        """
        self.x = x
        self.y = y
        self.zone_type = zone_type
        
        if height is None:
            if zone_type == "shallow":
                self.height = random.randint(80, 180)
            elif zone_type == "shipwreck":
                self.height = random.randint(40, 100)
            elif zone_type == "deep":
                self.height = random.randint(30, 70)
            else:
                self.height = random.randint(60, 150)
        else:
            self.height = height
            
        self.width = random.randint(6, 18)
        
        self.sway_offset = random.random() * math.pi * 2
        self.sway_speed = random.random() * 0.003 + 0.001
        self.sway_amount = random.randint(8, 30)
        
        if zone_type == "shallow":
            green_shades = [
                (34, 139, 34),
                (46, 139, 87),
                (60, 179, 113),
                (107, 142, 35),
            ]
        elif zone_type == "deep":
            green_shades = [
                (20, 60, 20),
                (30, 80, 40),
                (15, 50, 25),
            ]
        elif zone_type == "shipwreck":
            green_shades = [
                (50, 80, 40),
                (60, 90, 50),
            ]
        else:
            green_shades = [
                (34, 139, 34),
                (46, 139, 87),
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
        sway = math.sin(self.sway_offset) * self.sway_amount
        
        points = []
        segments = 5
        
        for i in range(segments + 1):
            progress = i / segments
            segment_sway = sway * progress
            wave = math.sin(self.sway_offset + progress * 2) * 3
            
            px = self.x + segment_sway + wave
            py = self.y - self.height * progress
            points.append((int(px), int(py)))
            
        left_points = []
        right_points = []
        
        for i, (px, py) in enumerate(points):
            if i < len(points) - 1:
                next_px, next_py = points[i + 1]
                dx = next_px - px
                dy = next_py - py
                length = math.sqrt(dx * dx + dy * dy) or 1
                nx = -dy / length
                ny = dx / length
            else:
                nx, ny = 0, 1 if left_points else -1
                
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
            
        all_points = left_points + right_points
        
        if len(all_points) >= 3:
            pygame.draw.polygon(surface, self.color, all_points)
            
            highlight_color = tuple(min(255, c + 30) for c in self.color)
            pygame.draw.lines(surface, highlight_color, False, left_points, 1)


class Coral:
    """珊瑚类 - 浅海特色"""
    
    def __init__(self, x, y, coral_type=None):
        """
        初始化珊瑚
        :param x: X坐标
        :param y: Y坐标
        :param coral_type: 珊瑚类型
        """
        self.x = x
        self.y = y
        
        if coral_type is None:
            self.coral_type = random.choice(["brain", "antler", "fan", "tube"])
        else:
            self.coral_type = coral_type
        
        coral_colors = [
            (255, 150, 150),
            (255, 200, 100),
            (255, 180, 180),
            (200, 150, 255),
            (150, 255, 200),
        ]
        self.color = random.choice(coral_colors)
        
        self.size = random.randint(30, 60)
        self.sway_offset = random.random() * math.pi * 2
        self.sway_speed = random.random() * 0.001 + 0.0005
        
    def update(self, dt):
        """更新珊瑚动画"""
        self.sway_offset += self.sway_speed * dt
        
    def draw(self, surface):
        """绘制珊瑚"""
        sway = math.sin(self.sway_offset) * 3
        
        if self.coral_type == "brain":
            self._draw_brain_coral(surface, sway)
        elif self.coral_type == "antler":
            self._draw_antler_coral(surface, sway)
        elif self.coral_type == "fan":
            self._draw_fan_coral(surface, sway)
        else:
            self._draw_tube_coral(surface, sway)
            
    def _draw_brain_coral(self, surface, sway):
        """绘制脑珊瑚"""
        center_x = self.x + sway
        center_y = self.y
        
        for i in range(3, 0, -1):
            radius = self.size * (i / 4)
            color = tuple(max(0, c - 20 * (3 - i)) for c in self.color)
            pygame.draw.circle(surface, color, (int(center_x), int(center_y - radius)), int(radius))
            
        for i in range(8):
            angle = math.pi * 2 * i / 8
            rx = center_x + math.cos(angle) * self.size * 0.3
            ry = center_y - self.size * 0.3 + math.sin(angle) * self.size * 0.1
            pygame.draw.circle(surface, self.color, (int(rx), int(ry)), int(self.size * 0.15))
            
    def _draw_antler_coral(self, surface, sway):
        """绘制鹿角珊瑚"""
        base_x = self.x + sway
        base_y = self.y
        
        branches = [
            {"angle": -0.8, "length": self.size * 0.7, "width": 8},
            {"angle": -0.3, "length": self.size * 0.9, "width": 10},
            {"angle": 0.2, "length": self.size * 0.8, "width": 9},
            {"angle": 0.7, "length": self.size * 0.6, "width": 7},
        ]
        
        for branch in branches:
            end_x = base_x + math.cos(branch["angle"] - math.pi / 2) * branch["length"]
            end_y = base_y - math.sin(branch["angle"] - math.pi / 2) * branch["length"]
            
            for j in range(3):
                sub_angle = branch["angle"] + (j - 1) * 0.5
                sub_length = branch["length"] * 0.4
                sub_end_x = end_x + math.cos(sub_angle - math.pi / 2) * sub_length
                sub_end_y = end_y - math.sin(sub_angle - math.pi / 2) * sub_length
                
                pygame.draw.line(surface, self.color,
                                (int(end_x), int(end_y)),
                                (int(sub_end_x), int(sub_end_y)),
                                max(1, int(branch["width"] * 0.5)))
                
            pygame.draw.line(surface, self.color,
                            (int(base_x), int(base_y)),
                            (int(end_x), int(end_y)),
                            branch["width"])
            
    def _draw_fan_coral(self, surface, sway):
        """绘制扇珊瑚"""
        center_x = self.x + sway
        center_y = self.y - self.size * 0.3
        
        segments = 12
        points = []
        
        for i in range(segments + 1):
            progress = i / segments
            angle = -math.pi / 2 + (progress - 0.5) * math.pi * 0.8
            
            fan_height = self.size * (0.5 + math.sin(progress * math.pi) * 0.5)
            fx = center_x + math.cos(angle) * fan_height
            fy = center_y - math.sin(angle) * fan_height
            
            points.append((int(fx), int(fy)))
            
        if len(points) >= 3:
            pygame.draw.polygon(surface, self.color, points)
            
            for i in range(1, segments):
                progress = i / segments
                mid_x = center_x
                mid_y = center_y
                
                pygame.draw.line(surface, 
                                tuple(max(0, c - 30) for c in self.color),
                                (int(mid_x), int(mid_y)),
                                points[i],
                                2)
                
    def _draw_tube_coral(self, surface, sway):
        """绘制管状珊瑚"""
        base_x = self.x + sway
        base_y = self.y
        
        tubes = [
            {"offset_x": -15, "height": self.size * 0.7, "width": 12},
            {"offset_x": 0, "height": self.size * 0.9, "width": 15},
            {"offset_x": 18, "height": self.size * 0.6, "width": 10},
        ]
        
        for tube in tubes:
            tx = base_x + tube["offset_x"]
            ty = base_y
            
            sway_offset = math.sin(self.sway_offset + tube["offset_x"] * 0.1) * 2
            top_x = tx + sway_offset
            top_y = ty - tube["height"]
            
            pygame.draw.ellipse(surface, self.color,
                               (int(top_x - tube["width"] / 2), 
                                int(top_y - tube["width"] / 4),
                                tube["width"], tube["width"] // 2))
            
            for j in range(4):
                progress = j / 4
                width = tube["width"] * (0.6 + progress * 0.4)
                cx = tx + sway_offset * progress
                cy = ty - tube["height"] * progress
                
                pygame.draw.circle(surface, self.color,
                                  (int(cx), int(cy)), int(width / 2))


class Rock:
    """礁石类"""
    
    def __init__(self, x, y, rock_type=None, zone_type="shallow"):
        """
        初始化礁石
        :param x: X坐标
        :param y: Y坐标
        :param rock_type: 礁石类型
        :param zone_type: 海域类型
        """
        self.x = x
        self.y = y
        self.zone_type = zone_type
        
        if rock_type is None:
            self.rock_type = random.choice(["boulder", "small", "sharp"])
        else:
            self.rock_type = rock_type
        
        if zone_type == "deep":
            self.color = (30, 30, 40)
        elif zone_type == "volcano":
            self.color = (80, 50, 40)
        elif zone_type == "shipwreck":
            self.color = (50, 60, 70)
        else:
            self.color = (70, 80, 90)
        
        self.size = random.randint(20, 50)
        self.points = self._generate_shape()
        
    def _generate_shape(self):
        """生成礁石形状"""
        points = []
        num_points = random.randint(5, 8)
        
        for i in range(num_points):
            angle = math.pi * 2 * i / num_points
            radius = self.size * (0.6 + random.random() * 0.6)
            
            if self.rock_type == "sharp":
                radius *= 0.8 if i % 2 == 0 else 1.3
            elif self.rock_type == "boulder":
                radius *= 0.9 + random.random() * 0.2
                
            px = self.x + math.cos(angle) * radius
            py = self.y + math.sin(angle) * radius * 0.7
            points.append((int(px), int(py)))
            
        return points
        
    def draw(self, surface):
        """绘制礁石"""
        if len(self.points) >= 3:
            pygame.draw.polygon(surface, self.color, self.points)
            
            highlight_color = tuple(min(255, c + 20) for c in self.color)
            pygame.draw.polygon(surface, highlight_color, self.points, 2)


class Shipwreck:
    """沉船类 - 沉船遗迹区特色"""
    
    def __init__(self, x, y):
        """
        初始化沉船
        :param x: X坐标
        :param y: Y坐标
        """
        self.x = x
        self.y = y
        self.size = random.randint(80, 120)
        self.rotation = random.random() * 0.4 - 0.2
        self.hull_color = (60, 50, 40)
        self.deck_color = (80, 70, 60)
        self.mast_color = (70, 60, 50)
        
    def draw(self, surface):
        """绘制沉船"""
        cos_r = math.cos(self.rotation)
        sin_r = math.sin(self.rotation)
        
        def rotate_point(px, py):
            rx = px * cos_r - py * sin_r
            ry = px * sin_r + py * cos_r
            return (int(self.x + rx), int(self.y + ry))
        
        hull_points = [
            (-self.size * 0.5, 0),
            (-self.size * 0.4, -self.size * 0.2),
            (self.size * 0.3, -self.size * 0.25),
            (self.size * 0.45, -self.size * 0.1),
            (self.size * 0.5, 0),
            (self.size * 0.3, self.size * 0.15),
            (-self.size * 0.2, self.size * 0.15),
        ]
        
        rotated_hull = [rotate_point(px, py) for px, py in hull_points]
        pygame.draw.polygon(surface, self.hull_color, rotated_hull)
        pygame.draw.polygon(surface, (90, 80, 70), rotated_hull, 2)
        
        deck_points = [
            (-self.size * 0.3, -self.size * 0.2),
            (-self.size * 0.2, -self.size * 0.35),
            (self.size * 0.15, -self.size * 0.35),
            (self.size * 0.25, -self.size * 0.25),
        ]
        
        rotated_deck = [rotate_point(px, py) for px, py in deck_points]
        pygame.draw.polygon(surface, self.deck_color, rotated_deck)
        
        mast_base = rotate_point(-self.size * 0.05, -self.size * 0.35)
        mast_top = rotate_point(-self.size * 0.05, -self.size * 0.7)
        
        pygame.draw.line(surface, self.mast_color, mast_base, mast_top, 4)


class LavaVent:
    """熔岩喷口类 - 火山熔岩区特色"""
    
    def __init__(self, x, y):
        """
        初始化熔岩喷口
        :param x: X坐标
        :param y: Y坐标
        """
        self.x = x
        self.y = y
        self.size = random.randint(30, 60)
        self.animation_offset = random.random() * math.pi * 2
        self.animation_speed = random.random() * 0.003 + 0.002
        
        self.lava_color = (255, 80, 20)
        self.rock_color = (60, 30, 20)
        self.glow_color = (255, 150, 50)
        
    def update(self, dt):
        """更新熔岩动画"""
        self.animation_offset += self.animation_speed * dt
        
    def draw(self, surface):
        """绘制熔岩喷口"""
        glow_intensity = 0.5 + math.sin(self.animation_offset) * 0.3
        
        rock_points = []
        for i in range(8):
            angle = math.pi * 2 * i / 8
            radius = self.size * (0.8 + random.random() * 0.4)
            px = self.x + math.cos(angle) * radius
            py = self.y + math.sin(angle) * radius * 0.5
            rock_points.append((int(px), int(py)))
            
        pygame.draw.polygon(surface, self.rock_color, rock_points)
        
        lava_radius = self.size * 0.4 * (0.8 + math.sin(self.animation_offset) * 0.2)
        
        for i in range(3, 0, -1):
            r = lava_radius * (i / 3 + 0.3)
            alpha = int(100 * glow_intensity * (4 - i) / 3)
            
            lava_surface = pygame.Surface((int(r * 2), int(r * 2)), pygame.SRCALPHA)
            pygame.draw.circle(lava_surface, 
                             (self.glow_color[0], self.glow_color[1], self.glow_color[2], alpha),
                             (int(r), int(r)), int(r))
            surface.blit(lava_surface, (int(self.x - r), int(self.y - r)))
            
        pygame.draw.circle(surface, self.lava_color,
                          (int(self.x), int(self.y)), int(lava_radius))


class Bubble:
    """气泡类"""
    
    def __init__(self, x=None, y=None, size=None, speed=None, zone_type="shallow"):
        """
        初始化气泡
        :param x: X坐标
        :param y: Y坐标
        :param size: 气泡大小
        :param speed: 上升速度
        :param zone_type: 海域类型
        """
        self.zone_type = zone_type
        
        if x is None:
            self.x = random.randint(0, SCREEN_WIDTH)
        else:
            self.x = x
            
        if y is None:
            self.y = SCREEN_HEIGHT + 10
        else:
            self.y = y
            
        if zone_type == "volcano":
            if size is None:
                self.size = random.randint(5, 18)
        else:
            if size is None:
                self.size = random.randint(3, 12)
            else:
                self.size = size
            
        if speed is None:
            if zone_type == "volcano":
                self.speed = random.uniform(1.0, 2.5) * (15 / self.size)
            else:
                self.speed = random.uniform(0.5, 1.5) * (15 / self.size)
        else:
            self.speed = speed
            
        self.wobble_offset = random.random() * math.pi * 2
        self.wobble_speed = random.uniform(0.002, 0.005)
        self.wobble_amount = random.uniform(5, 15)
        
        self.alpha = int(100 + (1 - self.size / 15) * 100)
        
    def update(self, dt):
        """
        更新气泡
        :param dt: 时间增量（毫秒）
        """
        move_amount = self.speed * dt / 16.67
        self.y -= move_amount
        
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
        if self.zone_type == "volcano":
            bubble_color = (255, 200, 150)
        else:
            bubble_color = (200, 230, 255)
            
        bubble_surface = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
        bubble_surface = bubble_surface.convert_alpha()
        
        pygame.draw.circle(
            bubble_surface,
            bubble_color,
            (self.size, self.size),
            self.size
        )
        bubble_surface.set_alpha(self.alpha)
        
        surface.blit(
            bubble_surface,
            (int(self.x - self.size), int(self.y - self.size))
        )
        
        highlight_size = int(self.size * 0.3)
        if highlight_size > 0:
            highlight_surface = pygame.Surface((highlight_size * 2, highlight_size * 2), pygame.SRCALPHA)
            highlight_surface = highlight_surface.convert_alpha()
            pygame.draw.circle(
                highlight_surface,
                (255, 255, 255),
                (highlight_size, highlight_size),
                highlight_size
            )
            highlight_surface.set_alpha(150)
            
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
        self.colors = OCEAN_COLORS
        self.current_zone_key = "shallow_coral"
        
        self.scroll_offset = 0
        self.scroll_speed = SCROLL_SPEED
        
        self.seaweeds = []
        self.corals = []
        self.rocks = []
        self.bubbles = []
        self.shipwrecks = []
        self.lava_vents = []
        
        self.bubble_spawn_timer = 0
        self.bubble_spawn_interval = BUBBLE_SPAWN_INTERVAL
        
        self.light_beams = []
        
        self._init_for_zone("shallow_coral")
        
    def _init_for_zone(self, zone_key):
        """
        根据海域初始化背景元素
        :param zone_key: 海域键名
        """
        self.current_zone_key = zone_key
        
        self.seaweeds.clear()
        self.corals.clear()
        self.rocks.clear()
        self.bubbles.clear()
        self.shipwrecks.clear()
        self.lava_vents.clear()
        self.light_beams.clear()
        
        zone_config = self._get_zone_config(zone_key)
        bg_config = zone_config.get("background", {})
        
        seagrass_density = bg_config.get("seagrass_density", 1.0)
        rock_density = bg_config.get("rock_density", 0.0)
        bubble_rate = bg_config.get("bubble_rate", 1.0)
        has_coral = bg_config.get("coral_enabled", False)
        has_wreck = bg_config.get("wreck_enabled", False)
        has_lava = bg_config.get("lava_enabled", False)
        
        zone_type = self._get_zone_type(zone_key)
        
        seagrass_count = int(SEAGRASS_COUNT * seagrass_density)
        if seagrass_count > 0:
            spacing = SCREEN_WIDTH / (seagrass_count + 1)
            for i in range(seagrass_count):
                x = spacing * (i + 1) + random.randint(-30, 30)
                y = SCREEN_HEIGHT
                self.seaweeds.append(Seaweed(x, y, zone_type=zone_type))
        
        if has_coral:
            coral_count = random.randint(3, 6)
            for _ in range(coral_count):
                x = random.randint(50, SCREEN_WIDTH - 50)
                y = SCREEN_HEIGHT - random.randint(20, 80)
                self.corals.append(Coral(x, y))
        
        rock_count = int(rock_density * 8)
        for _ in range(rock_count):
            x = random.randint(30, SCREEN_WIDTH - 30)
            y = SCREEN_HEIGHT - random.randint(10, 60)
            self.rocks.append(Rock(x, y, zone_type=zone_type))
        
        if has_wreck:
            wreck_count = random.randint(1, 2)
            for _ in range(wreck_count):
                x = random.randint(150, SCREEN_WIDTH - 150)
                y = SCREEN_HEIGHT - random.randint(80, 150)
                self.shipwrecks.append(Shipwreck(x, y))
        
        if has_lava:
            lava_count = random.randint(2, 4)
            for _ in range(lava_count):
                x = random.randint(80, SCREEN_WIDTH - 80)
                y = SCREEN_HEIGHT - random.randint(10, 40)
                self.lava_vents.append(LavaVent(x, y))
        
        bubble_count = int(BUBBLE_COUNT * bubble_rate)
        for _ in range(bubble_count):
            bubble = Bubble(zone_type=zone_type)
            bubble.y = random.randint(0, SCREEN_HEIGHT)
            self.bubbles.append(bubble)
        
        if zone_type in ["shallow", "shipwreck"]:
            for _ in range(5):
                beam = {
                    "x": random.randint(0, SCREEN_WIDTH),
                    "width": random.randint(30, 80),
                    "alpha": random.randint(10, 30),
                    "wobble_offset": random.random() * math.pi * 2,
                    "wobble_speed": random.uniform(0.001, 0.002),
                }
                self.light_beams.append(beam)
        
        top, mid, bottom = self._get_zone_colors(zone_key)
        self.colors = [top, mid, bottom]
        
    def _get_zone_type(self, zone_key):
        """
        获取海域类型简码
        :param zone_key: 海域键名
        :return: 类型简码
        """
        if zone_key == "shallow_coral":
            return "shallow"
        elif zone_key == "shipwreck":
            return "shipwreck"
        elif zone_key == "deep_trench":
            return "deep"
        elif zone_key == "volcano":
            return "volcano"
        return "shallow"
        
    def _get_zone_config(self, zone_key):
        """
        获取海域配置
        :param zone_key: 海域键名
        :return: 配置字典
        """
        from constants import ZONE_TYPES
        return ZONE_TYPES.get(zone_key, ZONE_TYPES["shallow_coral"])
        
    def _get_zone_colors(self, zone_key):
        """
        获取海域背景颜色
        :param zone_key: 海域键名
        :return: (top_color, mid_color, bottom_color)
        """
        zone_config = self._get_zone_config(zone_key)
        bg_config = zone_config.get("background", {})
        return (
            bg_config.get("top_color", (0, 50, 80)),
            bg_config.get("mid_color", (0, 60, 100)),
            bg_config.get("bottom_color", (0, 70, 120)),
        )
        
    def switch_zone(self, zone_key):
        """
        切换海域
        :param zone_key: 目标海域键名
        """
        self._init_for_zone(zone_key)
        
    def update(self, dt):
        """
        更新背景
        :param dt: 时间增量（毫秒）
        """
        self.scroll_offset += self.scroll_speed * dt / 16.67
        self.scroll_offset %= 100
        
        for seaweed in self.seaweeds:
            seaweed.update(dt)
            
        for coral in self.corals:
            coral.update(dt)
            
        for lava_vent in self.lava_vents:
            lava_vent.update(dt)
            
        zone_type = self._get_zone_type(self.current_zone_key)
        zone_config = self._get_zone_config(self.current_zone_key)
        bg_config = zone_config.get("background", {})
        bubble_rate = bg_config.get("bubble_rate", 1.0)
        
        self.bubble_spawn_timer += dt
        adjusted_interval = self.bubble_spawn_interval / bubble_rate
        
        if self.bubble_spawn_timer >= adjusted_interval:
            self.bubble_spawn_timer = 0
            spawn_chance = 0.3 * bubble_rate
            if random.random() < spawn_chance:
                self.bubbles.append(Bubble(zone_type=zone_type))
                
        for bubble in self.bubbles[:]:
            bubble.update(dt)
            if bubble.is_off_screen():
                self.bubbles.remove(bubble)
                
        for beam in self.light_beams:
            beam["wobble_offset"] += beam["wobble_speed"] * dt
            
    def draw(self, surface):
        """
        绘制背景
        :param surface: 绘制表面
        """
        self._draw_ocean_gradient(surface)
        
        self._draw_light_beams(surface)
        
        for rock in self.rocks:
            rock.draw(surface)
            
        for shipwreck in self.shipwrecks:
            shipwreck.draw(surface)
            
        for lava_vent in self.lava_vents:
            lava_vent.draw(surface)
            
        for seaweed in self.seaweeds:
            seaweed.draw(surface)
            
        for coral in self.corals:
            coral.draw(surface)
            
        for bubble in self.bubbles:
            bubble.draw(surface)
            
    def _draw_ocean_gradient(self, surface):
        """
        绘制海洋渐变背景
        :param surface: 绘制表面
        """
        top_color, mid_color, bottom_color = self.colors
        
        height = SCREEN_HEIGHT
        for y in range(height):
            progress = y / height
            
            if progress < 0.5:
                t = progress * 2
                r = int(top_color[0] + (mid_color[0] - top_color[0]) * t)
                g = int(top_color[1] + (mid_color[1] - top_color[1]) * t)
                b = int(top_color[2] + (mid_color[2] - top_color[2]) * t)
            else:
                t = (progress - 0.5) * 2
                r = int(mid_color[0] + (bottom_color[0] - mid_color[0]) * t)
                g = int(mid_color[1] + (bottom_color[1] - mid_color[1]) * t)
                b = int(mid_color[2] + (bottom_color[2] - mid_color[2]) * t)
                
            pygame.draw.line(surface, (r, g, b), (0, y), (SCREEN_WIDTH, y))
            
    def _draw_light_beams(self, surface):
        """
        绘制水下光斑
        :param surface: 绘制表面
        """
        for beam in self.light_beams:
            beam_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            beam_surface = beam_surface.convert_alpha()
            
            wobble = math.sin(beam["wobble_offset"]) * 20
            base_x = beam["x"] + wobble
            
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
                pygame.draw.polygon(
                    beam_surface,
                    (255, 255, 200),
                    all_points
                )
                beam_surface.set_alpha(beam["alpha"])
                
            surface.blit(beam_surface, (0, 0))
            
    def reset(self):
        """重置背景状态"""
        self.scroll_offset = 0
        self._init_for_zone("shallow_coral")
