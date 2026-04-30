"""
海域管理器模块
负责管理多海域场景探索、无缝切换、特殊效果等
"""
import pygame
import random
import math
from constants import (
    ZONE_TYPES,
    ZONE_MAP,
    ZONE_EDGE_THRESHOLD,
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    BLACK,
    WHITE,
    GOLD,
)


class ZoneManager:
    """海域管理器 - 负责管理游戏中的多个海域"""
    
    def __init__(self):
        """初始化海域管理器"""
        self.current_zone_key = "shallow_coral"
        self.current_zone = ZONE_TYPES[self.current_zone_key]
        
        self.zone_map = ZONE_MAP
        self.zone_width = SCREEN_WIDTH
        self.zone_height = SCREEN_HEIGHT
        
        self.transition_timer = 0
        self.is_transitioning = False
        self.transition_from_zone = None
        self.transition_to_zone = None
        self.transition_progress = 0.0
        self.transition_direction = None
        
        self.damage_timer = 0
        
        self.fog_surface = None
        self._init_fog_surface()
        
    def _init_fog_surface(self):
        """初始化视野迷雾表面"""
        self.fog_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        self.fog_surface = self.fog_surface.convert_alpha()
        
    def get_current_zone(self):
        """
        获取当前海域
        :return: 当前海域配置字典
        """
        return self.current_zone
    
    def get_current_zone_key(self):
        """
        获取当前海域键名
        :return: 海域键名字符串
        """
        return self.current_zone_key
    
    def get_zone_name(self):
        """
        获取当前海域名称
        :return: 海域名称
        """
        return self.current_zone["name"]
    
    def get_zone_description(self):
        """
        获取当前海域描述
        :return: 海域描述
        """
        return self.current_zone["description"]
    
    def get_visibility_radius(self):
        """
        获取当前海域的视野迷雾半径
        :return: 视野半径，0表示无迷雾
        """
        return self.current_zone.get("visibility_radius", 0)
    
    def get_damage_per_second(self):
        """
        获取当前海域的每秒伤害
        :return: 每秒伤害值
        """
        return self.current_zone.get("damage_per_second", 0)
    
    def get_creature_weights(self):
        """
        获取当前海域的生物生成权重
        :return: 生物类型到权重的映射
        """
        return self.current_zone.get("creature_weights", {})
    
    def get_powerup_weights(self):
        """
        获取当前海域的道具生成权重
        :return: 道具类型到权重的映射
        """
        return self.current_zone.get("powerup_weights", {})
    
    def get_background_config(self):
        """
        获取当前海域的背景配置
        :return: 背景配置字典
        """
        return self.current_zone.get("background", {})
    
    def is_safe_zone(self):
        """
        检查当前海域是否为安全区
        :return: 是否安全
        """
        return self.current_zone.get("is_safe", False)
    
    def check_edge_transition(self, player_x, player_y, player_size):
        """
        检查玩家是否到达海域边界，需要切换
        :param player_x: 玩家X坐标
        :param player_y: 玩家Y坐标
        :param player_size: 玩家尺寸
        :return: (方向, target_zone) - 如果不需要切换返回 (None, None)
        """
        if self.is_transitioning:
            return None, None
        
        edge_threshold = ZONE_EDGE_THRESHOLD
        adjacent_zones = self.current_zone.get("adjacent_zones", {})
        
        if player_x - player_size < edge_threshold:
            target_zone = adjacent_zones.get("left")
            if target_zone:
                return "left", target_zone
                
        elif player_x + player_size > SCREEN_WIDTH - edge_threshold:
            target_zone = adjacent_zones.get("right")
            if target_zone:
                return "right", target_zone
                
        elif player_y - player_size < edge_threshold:
            target_zone = adjacent_zones.get("up")
            if target_zone:
                return "up", target_zone
                
        elif player_y + player_size > SCREEN_HEIGHT - edge_threshold:
            target_zone = adjacent_zones.get("down")
            if target_zone:
                return "down", target_zone
        
        return None, None
    
    def get_new_position_after_transition(self, direction, old_x, old_y, player_size):
        """
        获取切换后玩家的新位置
        :param direction: 切换方向
        :param old_x: 旧X坐标
        :param old_y: 旧Y坐标
        :param player_size: 玩家尺寸
        :return: (new_x, new_y)
        """
        edge_margin = player_size + ZONE_EDGE_THRESHOLD + 10
        
        if direction == "right":
            return (edge_margin, old_y)
        elif direction == "left":
            return (SCREEN_WIDTH - edge_margin, old_y)
        elif direction == "down":
            return (old_x, edge_margin)
        elif direction == "up":
            return (old_x, SCREEN_HEIGHT - edge_margin)
        
        return (old_x, old_y)
    
    def start_transition(self, direction, target_zone_key):
        """
        开始海域切换过渡
        :param direction: 切换方向 (left, right, up, down)
        :param target_zone_key: 目标海域键名
        """
        if target_zone_key not in ZONE_TYPES:
            return
        
        self.is_transitioning = True
        self.transition_from_zone = self.current_zone_key
        self.transition_to_zone = target_zone_key
        self.transition_progress = 0.0
        self.transition_direction = direction
        self.transition_timer = 0
        
    def update_transition(self, dt):
        """
        更新过渡状态
        :param dt: 时间增量(毫秒)
        :return: 是否完成过渡
        """
        if not self.is_transitioning:
            return False
        
        self.transition_timer += dt
        transition_duration = 800  # 800毫秒过渡时间
        self.transition_progress = min(1.0, self.transition_timer / transition_duration)
        
        if self.transition_progress >= 1.0:
            self._complete_transition()
            return True
        
        return False
    
    def _complete_transition(self):
        """完成海域切换"""
        self.current_zone_key = self.transition_to_zone
        self.current_zone = ZONE_TYPES[self.current_zone_key]
        
        self.is_transitioning = False
        self.transition_from_zone = None
        self.transition_to_zone = None
        self.transition_progress = 0.0
        self.transition_direction = None
        self.transition_timer = 0
        
    def get_transition_player_offset(self):
        """
        获取过渡期间的玩家位置偏移（用于无缝切换视觉效果）
        :return: (offset_x, offset_y)
        """
        if not self.is_transitioning:
            return (0, 0)
        
        progress = self.transition_progress
        direction = self.transition_direction
        
        if direction == "right":
            return (progress * SCREEN_WIDTH, 0)
        elif direction == "left":
            return (-progress * SCREEN_WIDTH, 0)
        elif direction == "down":
            return (0, progress * SCREEN_HEIGHT)
        elif direction == "up":
            return (0, -progress * SCREEN_HEIGHT)
        
        return (0, 0)
    
    def get_transition_position(self, original_x, original_y):
        """
        获取过渡期间的新位置（从哪个方向进入）
        :param original_x: 原X坐标
        :param original_y: 原Y坐标
        :return: (new_x, new_y)
        """
        direction = self.transition_direction
        
        if direction == "right":
            return (original_x - SCREEN_WIDTH + ZONE_EDGE_THRESHOLD * 2, original_y)
        elif direction == "left":
            return (original_x + SCREEN_WIDTH - ZONE_EDGE_THRESHOLD * 2, original_y)
        elif direction == "down":
            return (original_x, original_y - SCREEN_HEIGHT + ZONE_EDGE_THRESHOLD * 2)
        elif direction == "up":
            return (original_x, original_y + SCREEN_HEIGHT - ZONE_EDGE_THRESHOLD * 2)
        
        return (original_x, original_y)
    
    def update_damage(self, dt, player):
        """
        更新海域伤害
        :param dt: 时间增量(毫秒)
        :param player: 玩家鲨鱼对象
        :return: 是否造成了伤害
        """
        damage_per_second = self.get_damage_per_second()
        
        if damage_per_second <= 0:
            return False
        
        if player.is_invincible or player.temporary_invincible:
            return False
        
        self.damage_timer += dt
        
        if self.damage_timer >= 1000:
            self.damage_timer = 0
            damage = damage_per_second
            player.health = max(0, player.health - damage)
            return True
        
        return False
    
    def draw_fog(self, surface, player_x, player_y):
        """
        绘制视野迷雾
        :param surface: 绘制表面
        :param player_x: 玩家X坐标
        :param player_y: 玩家Y坐标
        """
        visibility_radius = self.get_visibility_radius()
        
        if visibility_radius <= 0:
            return
        
        self.fog_surface.fill((0, 0, 0, 0))
        
        fog_color = (0, 0, 0, 200)
        
        pygame.draw.rect(self.fog_surface, fog_color, 
                        (0, 0, SCREEN_WIDTH, SCREEN_HEIGHT))
        
        if visibility_radius > 0:
            hole_surface = pygame.Surface((visibility_radius * 2, visibility_radius * 2), pygame.SRCALPHA)
            hole_surface = hole_surface.convert_alpha()
            
            for i in range(int(visibility_radius), 0, -5):
                alpha = int(255 * (1 - i / visibility_radius))
                pygame.draw.circle(hole_surface, (255, 255, 255, alpha),
                                  (int(visibility_radius), int(visibility_radius)), i)
            
            hole_surface.set_colorkey((255, 255, 255))
            
            blend_surface = pygame.Surface((visibility_radius * 2, visibility_radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(blend_surface, (0, 0, 0, 0),
                              (int(visibility_radius), int(visibility_radius)), int(visibility_radius))
            
            for i in range(int(visibility_radius), 0, -2):
                alpha = int(200 * (1 - i / visibility_radius))
                pygame.draw.circle(self.fog_surface, (0, 0, 0, alpha),
                                  (int(player_x), int(player_y)), i)
            
            pygame.draw.circle(self.fog_surface, (0, 0, 0, 0),
                              (int(player_x), int(player_y)), int(visibility_radius * 0.3))
        
        surface.blit(self.fog_surface, (0, 0))
    
    def draw_zone_indicator(self, surface, font):
        """
        绘制海域指示器
        :param surface: 绘制表面
        :param font: 字体对象
        """
        zone_name = self.get_zone_name()
        is_safe = self.is_safe_zone()
        
        if is_safe:
            name_color = GOLD
        else:
            name_color = (255, 100, 100)
        
        name_text = font.render(f"当前海域: {zone_name}", True, name_color)
        name_rect = name_text.get_rect()
        name_rect.centerx = SCREEN_WIDTH // 2
        name_rect.top = 20
        surface.blit(name_text, name_rect)
        
        if self.get_damage_per_second() > 0:
            damage_text = font.render(f"环境伤害: -{self.get_damage_per_second()}/秒", True, (255, 50, 50))
            damage_rect = damage_text.get_rect()
            damage_rect.centerx = SCREEN_WIDTH // 2
            damage_rect.top = name_rect.bottom + 5
            surface.blit(damage_text, damage_rect)
        
        if self.is_transitioning:
            transition_text = font.render("海域切换中...", True, WHITE)
            transition_rect = transition_text.get_rect()
            transition_rect.centerx = SCREEN_WIDTH // 2
            transition_rect.centery = SCREEN_HEIGHT // 2
            surface.blit(transition_text, transition_rect)
    
    def get_zone_background_colors(self):
        """
        获取当前海域的背景颜色
        :return: (top_color, mid_color, bottom_color)
        """
        bg_config = self.get_background_config()
        return (
            bg_config.get("top_color", (0, 50, 80)),
            bg_config.get("mid_color", (0, 60, 100)),
            bg_config.get("bottom_color", (0, 70, 120)),
        )
    
    def get_seagrass_density(self):
        """
        获取当前海域的水草密度
        :return: 密度系数
        """
        return self.get_background_config().get("seagrass_density", 1.0)
    
    def get_bubble_rate(self):
        """
        获取当前海域的气泡生成速率
        :return: 速率系数
        """
        return self.get_background_config().get("bubble_rate", 1.0)
    
    def get_rock_density(self):
        """
        获取当前海域的礁石密度
        :return: 密度系数
        """
        return self.get_background_config().get("rock_density", 0.0)
    
    def has_coral(self):
        """
        检查当前海域是否有珊瑚
        :return: 是否有珊瑚
        """
        return self.get_background_config().get("coral_enabled", False)
    
    def has_wreck(self):
        """
        检查当前海域是否有沉船
        :return: 是否有沉船
        """
        return self.get_background_config().get("wreck_enabled", False)
    
    def has_lava(self):
        """
        检查当前海域是否有熔岩效果
        :return: 是否有熔岩
        """
        return self.get_background_config().get("lava_enabled", False)
    
    def reset(self):
        """重置海域状态"""
        self.current_zone_key = "shallow_coral"
        self.current_zone = ZONE_TYPES[self.current_zone_key]
        self.is_transitioning = False
        self.transition_timer = 0
        self.damage_timer = 0
