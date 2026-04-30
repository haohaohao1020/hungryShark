"""
道具模块
包含所有游戏道具的基类和具体实现
"""
import pygame
import random
import math
from constants import (
    POWERUP_TYPES,
    POWERUP_SPAWN_INTERVAL,
    POWERUP_SPAWN_CHANCE,
    POWERUP_SIZE,
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    calculate_distance,
)


class PowerUp:
    """道具基类"""
    
    def __init__(self, powerup_type, x=None, y=None):
        """
        初始化道具
        :param powerup_type: 道具类型字符串
        :param x: X坐标，为None时随机生成
        :param y: Y坐标，为None时随机生成
        """
        self.powerup_type = powerup_type
        
        # 获取道具配置
        config = POWERUP_TYPES[powerup_type]
        self.name = config["name"]
        self.description = config["description"]
        self.duration = config["duration"]  # 持续时间（毫秒），0表示即时效果
        self.color = config["color"]
        self.effect = config["effect"]
        
        # 位置
        if x is None or y is None:
            # 随机生成在屏幕内
            margin = POWERUP_SIZE * 2
            self.x = random.randint(margin, SCREEN_WIDTH - margin)
            self.y = random.randint(margin, SCREEN_HEIGHT - margin)
        else:
            self.x = x
            self.y = y
            
        # 动画效果
        self.float_offset = random.random() * math.pi * 2
        self.float_speed = 0.003
        self.pulse_offset = random.random() * math.pi * 2
        self.pulse_speed = 0.005
        self.size = POWERUP_SIZE
        
    def update(self, dt):
        """
        更新道具状态（动画效果）
        :param dt: 时间增量（毫秒）
        """
        # 漂浮效果
        self.float_offset += self.float_speed * dt
        # 脉冲效果（大小变化）
        self.pulse_offset += self.pulse_speed * dt
        
    def get_collision_radius(self):
        """
        获取碰撞检测半径
        :return: 碰撞半径
        """
        # 应用脉冲效果
        pulse_multiplier = 1.0 + 0.2 * math.sin(self.pulse_offset)
        return self.size * pulse_multiplier
        
    def get_draw_position(self):
        """
        获取绘制位置（应用漂浮效果）
        :return: (x, y) 坐标
        """
        float_y = math.sin(self.float_offset) * 5
        return (self.x, self.y + float_y)
        
    def draw(self, surface):
        """
        绘制道具
        :param surface: 绘制表面
        """
        x, y = self.get_draw_position()
        radius = self.get_collision_radius()
        
        # 绘制外圈光晕（使用多个半透明表面层叠实现）
        halo_radius = radius * 1.5
        center_halo = (int(halo_radius), int(halo_radius))
        
        # 创建渐变色光晕 - 使用多层半透明表面
        for i in range(5, 0, -1):
            r = int(halo_radius * (i / 5))
            alpha = int(50 * (i / 5))
            
            # 为每一层创建单独的 surface
            layer_surface = pygame.Surface((int(halo_radius * 2), int(halo_radius * 2)), pygame.SRCALPHA)
            layer_surface = layer_surface.convert_alpha()
            
            # 计算颜色（RGB）
            halo_color_rgb = (
                min(255, self.color[0] + 50),
                min(255, self.color[1] + 50),
                min(255, self.color[2] + 50)
            )
            
            # 绘制圆形（使用 RGB 颜色）
            pygame.draw.circle(layer_surface, halo_color_rgb, center_halo, r)
            
            # 设置整个 surface 的 alpha 值
            layer_surface.set_alpha(alpha)
            
            # 绘制到主表面
            surface.blit(
                layer_surface,
                (int(x - halo_radius), int(y - halo_radius))
            )
        
        # 绘制主体圆形
        pygame.draw.circle(surface, self.color, (int(x), int(y)), int(radius))
        
        # 绘制内部图案（根据道具类型）
        inner_radius = radius * 0.6
        if self.effect == "restore_hunger":
            # 恢复饥饿值：食物图标（简化为弧形）
            start_angle = -math.pi / 4
            end_angle = math.pi / 4
            pygame.draw.arc(
                surface,
                (255, 255, 255),
                (int(x - inner_radius), int(y - inner_radius),
                 int(inner_radius * 2), int(inner_radius * 2)),
                start_angle, end_angle, int(radius * 0.2)
            )
            # 再画一个方向
            start_angle = math.pi * 3 / 4
            end_angle = math.pi * 5 / 4
            pygame.draw.arc(
                surface,
                (255, 255, 255),
                (int(x - inner_radius), int(y - inner_radius),
                 int(inner_radius * 2), int(inner_radius * 2)),
                start_angle, end_angle, int(radius * 0.2)
            )
            
        elif self.effect == "restore_health":
            # 恢复血量：十字
            pygame.draw.line(
                surface, (255, 255, 255),
                (int(x), int(y - inner_radius * 0.8)),
                (int(x), int(y + inner_radius * 0.8)),
                int(radius * 0.2)
            )
            pygame.draw.line(
                surface, (255, 255, 255),
                (int(x - inner_radius * 0.8), int(y)),
                (int(x + inner_radius * 0.8), int(y)),
                int(radius * 0.2)
            )
            
        elif self.effect == "invincible":
            # 无敌：盾牌或星星（这里用星形）
            star_points = []
            for i in range(10):
                angle = math.pi * 2 * i / 10 - math.pi / 2
                r = inner_radius * 0.8 if i % 2 == 0 else inner_radius * 0.4
                star_points.append((
                    int(x + math.cos(angle) * r),
                    int(y + math.sin(angle) * r)
                ))
            pygame.draw.polygon(surface, (255, 255, 255), star_points)
            
        elif self.effect == "double_score":
            # 双倍分数："x2"
            # 简化为两个圆圈
            pygame.draw.circle(
                surface, (255, 255, 255),
                (int(x - inner_radius * 0.3), int(y)), int(radius * 0.2)
            )
            pygame.draw.circle(
                surface, (255, 255, 255),
                (int(x + inner_radius * 0.3), int(y)), int(radius * 0.2)
            )
            
        elif self.effect == "speed":
            # 加速：闪电
            lightning_points = [
                (x, y - inner_radius * 0.8),
                (x - inner_radius * 0.3, y),
                (x + inner_radius * 0.1, y),
                (x - inner_radius * 0.1, y + inner_radius * 0.8),
                (x + inner_radius * 0.3, y),
                (x - inner_radius * 0.1, y),
            ]
            # 转换为整数
            lightning_points = [(int(px), int(py)) for px, py in lightning_points]
            pygame.draw.polygon(surface, (255, 255, 255), lightning_points)
            
        # 绘制边框
        pygame.draw.circle(
            surface,
            (min(255, self.color[0] + 80), min(255, self.color[1] + 80), min(255, self.color[2] + 80)),
            (int(x), int(y)), int(radius), 2
        )


class PowerUpManager:
    """道具管理器"""
    
    def __init__(self):
        """初始化道具管理器"""
        self.powerups = []
        self.spawn_timer = 0
        self.spawn_interval = POWERUP_SPAWN_INTERVAL
        self.spawn_chance = POWERUP_SPAWN_CHANCE
        
        self.current_zone_key = "shallow_coral"
        self.zone_powerup_weights = self._get_default_weights()
        
    def _get_default_weights(self):
        """
        获取默认道具权重
        :return: 权重字典
        """
        weights = {}
        for powerup_type in POWERUP_TYPES.keys():
            weights[powerup_type] = 1.0
        return weights
        
    def set_zone(self, zone_key):
        """
        设置当前海域
        :param zone_key: 海域键名
        """
        self.current_zone_key = zone_key
        
        try:
            from constants import ZONE_TYPES
            zone_config = ZONE_TYPES.get(zone_key, {})
            powerup_weights = zone_config.get("powerup_weights", None)
            
            if powerup_weights:
                self.zone_powerup_weights = powerup_weights.copy()
            else:
                self.zone_powerup_weights = self._get_default_weights()
        except:
            self.zone_powerup_weights = self._get_default_weights()
        
    def update(self, dt):
        """
        更新所有道具
        :param dt: 时间增量（毫秒）
        """
        self.spawn_timer += dt
        
        if self.spawn_timer >= self.spawn_interval:
            self.spawn_timer = 0
            if random.random() < self.spawn_chance:
                self._spawn_powerup()
                
        for powerup in self.powerups:
            powerup.update(dt)
            
    def _spawn_powerup(self):
        """生成新道具（使用海域特定权重）"""
        types = []
        weights = []
        
        for powerup_type, weight in self.zone_powerup_weights.items():
            if weight > 0:
                types.append(powerup_type)
                weights.append(weight)
                
        if not types:
            types = list(POWERUP_TYPES.keys())
            weights = [1.0 for _ in types]
        
        total = sum(weights)
        if total > 0:
            weights = [w / total for w in weights]
        else:
            weights = [1.0 / len(types) for _ in types]
        
        selected_type = random.choices(types, weights=weights, k=1)[0]
        
        powerup = PowerUp(selected_type)
        self.powerups.append(powerup)
        
    def check_collisions(self, player_shark):
        """
        检查与玩家的碰撞
        :param player_shark: 玩家鲨鱼对象
        :return: 被收集的道具列表
        """
        collected = []
        player_radius = player_shark.get_collision_radius()
        
        for powerup in self.powerups[:]:
            powerup_radius = powerup.get_collision_radius()
            dist = calculate_distance(player_shark.x, player_shark.y, powerup.x, powerup.y)
            
            if dist < player_radius + powerup_radius:
                collected.append(powerup)
                self.powerups.remove(powerup)
                
        return collected
        
    def remove_powerup(self, powerup):
        """
        移除指定道具
        :param powerup: 要移除的道具
        """
        if powerup in self.powerups:
            self.powerups.remove(powerup)
            
    def draw(self, surface):
        """
        绘制所有道具
        :param surface: 绘制表面
        """
        for powerup in self.powerups:
            powerup.draw(surface)
            
    def clear(self):
        """清空所有道具"""
        self.powerups.clear()
