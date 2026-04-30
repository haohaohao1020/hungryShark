"""
海洋生物模块
包含所有海洋生物的基类和具体实现
"""
import pygame
import random
import math
from constants import (
    CREATURE_TYPES,
    WILD_SHARK_SIZES,
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    GREEN,
    RED,
    AGGRO_DISTANCE,
    ATTACK_COOLDOWN,
    calculate_distance,
    calculate_angle,
    draw_fish,
    draw_turtle,
    draw_whale,
    draw_shark,
)


class Creature:
    """海洋生物基类"""
    
    def __init__(self, creature_type, x=None, y=None, level=1):
        """
        初始化海洋生物
        :param creature_type: 生物类型字符串
        :param x: X坐标，为None时随机生成
        :param y: Y坐标，为None时随机生成
        :param level: 生物等级（主要用于野生鲨鱼）
        """
        self.creature_type = creature_type
        
        # 获取生物类型配置
        if creature_type == "wild_shark":
            # 野生鲨鱼根据level参数确定属性
            size_index = min(level - 1, len(WILD_SHARK_SIZES) - 1)
            config = WILD_SHARK_SIZES[size_index].copy()
            self.wild_shark_name = config["name"]
        else:
            config = CREATURE_TYPES[creature_type].copy()
            self.wild_shark_name = None
            
        # 基础属性
        self.name = config["name"]
        self.level = config["level"]
        self.base_size = config["size"] if creature_type == "wild_shark" else config["base_size"]
        self.base_speed = config["speed"] if creature_type == "wild_shark" else config["base_speed"]
        self.health = config["health"]
        self.damage = config["damage"]
        self.score = config["score"]
        self.exp = config["exp"]
        self.color = config["color"]
        self.movement = config["movement"]
        
        # 实际属性（可能根据等级调整）
        self.size = self.base_size
        self.speed = self.base_speed
        
        # 位置和移动
        if x is None or y is None:
            # 随机生成位置（从屏幕边缘）
            self._spawn_at_edge()
        else:
            self.x = x
            self.y = y
            
        # 移动方向
        self.angle = 0
        self.facing_right = True  # 默认向右
        
        # 移动模式相关参数
        self.movement_timer = 0
        self.movement_state = 0
        self.wander_angle = random.random() * math.pi * 2
        self.float_offset = 0
        self.float_speed = random.random() * 0.02 + 0.01
        
        # 追踪目标相关（用于有追击行为的生物）
        self.target_x = self.x
        self.target_y = self.y
        self.is_aggroed = False
        
        # 攻击冷却（用于野生鲨鱼）
        self.attack_cooldown = 0
        self.last_attack_time = 0
        
        # 渲染颜色（根据是否可吃动态变化）
        self.render_color = self.color
        self.is_edible = False
        
    def _spawn_at_edge(self):
        """从屏幕边缘随机生成"""
        # 决定从哪个边缘生成
        edge = random.choice(["left", "right", "top", "bottom"])
        
        if edge == "left":
            # 从左边生成，向右移动
            self.x = -self.size
            self.y = random.randint(self.size, SCREEN_HEIGHT - self.size)
            self.angle = 0
            self.facing_right = True
        elif edge == "right":
            # 从右边生成，向左移动
            self.x = SCREEN_WIDTH + self.size
            self.y = random.randint(self.size, SCREEN_HEIGHT - self.size)
            self.angle = math.pi
            self.facing_right = False
        elif edge == "top":
            # 从上边生成，向下移动
            self.x = random.randint(self.size, SCREEN_WIDTH - self.size)
            self.y = -self.size
            self.angle = math.pi / 2
            # 随机左右朝向
            self.facing_right = random.choice([True, False])
        else:  # bottom
            # 从下边生成，向上移动
            self.x = random.randint(self.size, SCREEN_WIDTH - self.size)
            self.y = SCREEN_HEIGHT + self.size
            self.angle = -math.pi / 2
            # 随机左右朝向
            self.facing_right = random.choice([True, False])
            
    def update(self, dt, player_shark=None):
        """
        更新生物状态
        :param dt: 时间增量（毫秒）
        :param player_shark: 玩家鲨鱼对象（用于追击行为）
        """
        # 更新攻击冷却
        if self.attack_cooldown > 0:
            self.attack_cooldown -= dt
            
        # 根据移动模式更新
        if self.movement == "wander":
            self._update_wander(dt)
        elif self.movement == "straight":
            self._update_straight(dt)
        elif self.movement == "chase":
            self._update_chase(dt, player_shark)
        elif self.movement == "float":
            self._update_float(dt)
        elif self.movement == "hunt":
            self._update_hunt(dt, player_shark)
            
    def _update_wander(self, dt):
        """随机游荡移动模式"""
        # 随机改变方向
        self.movement_timer += dt
        if self.movement_timer > 2000:  # 每2秒改变一次方向
            self.movement_timer = 0
            angle_change = (random.random() - 0.5) * 0.5  # -0.25到0.25弧度
            self.wander_angle += angle_change
            # 限制角度变化幅度
            self.wander_angle = (self.wander_angle + math.pi * 2) % (math.pi * 2)
            
        # 计算移动方向
        dx = math.cos(self.wander_angle)
        dy = math.sin(self.wander_angle)
        
        # 更新位置
        move_amount = self.speed * dt / 16.67
        self.x += dx * move_amount
        self.y += dy * move_amount
        
        # 更新朝向
        if dx > 0.1:
            self.facing_right = True
        elif dx < -0.1:
            self.facing_right = False
            
        # 更新角度（用于绘图）
        if abs(dx) > 0.01 or abs(dy) > 0.01:
            target_angle = math.atan2(dy, dx)
            # 平滑过渡
            angle_diff = target_angle - self.angle
            while angle_diff > math.pi:
                angle_diff -= 2 * math.pi
            while angle_diff < -math.pi:
                angle_diff += 2 * math.pi
            self.angle += angle_diff * 0.05
            
    def _update_straight(self, dt):
        """直线移动模式"""
        # 保持当前方向移动
        dx = math.cos(self.angle)
        dy = math.sin(self.angle)
        
        move_amount = self.speed * dt / 16.67
        self.x += dx * move_amount
        self.y += dy * move_amount
        
    def _update_chase(self, dt, player_shark):
        """追击玩家模式"""
        if player_shark is None:
            self._update_wander(dt)
            return
            
        # 计算到玩家的方向
        dx = player_shark.x - self.x
        dy = player_shark.y - self.y
        dist = math.sqrt(dx * dx + dy * dy)
        
        if dist > 0:
            dx /= dist
            dy /= dist
            
        # 移动
        move_amount = self.speed * dt / 16.67
        self.x += dx * move_amount
        self.y += dy * move_amount
        
        # 更新朝向
        if dx > 0.1:
            self.facing_right = True
        elif dx < -0.1:
            self.facing_right = False
            
        # 更新角度
        if abs(dx) > 0.01 or abs(dy) > 0.01:
            target_angle = math.atan2(dy, dx)
            angle_diff = target_angle - self.angle
            while angle_diff > math.pi:
                angle_diff -= 2 * math.pi
            while angle_diff < -math.pi:
                angle_diff += 2 * math.pi
            self.angle += angle_diff * 0.1
            
    def _update_float(self, dt):
        """上下漂浮移动模式"""
        # 主要水平移动，轻微上下漂浮
        self.float_offset += self.float_speed * dt
        
        # 基础水平方向
        dx = 1 if self.facing_right else -1
        dy = math.sin(self.float_offset) * 0.5  # 上下波动
        
        # 规范化
        length = math.sqrt(dx * dx + dy * dy)
        if length > 0:
            dx /= length
            dy /= length
            
        # 移动
        move_amount = self.speed * dt / 16.67
        self.x += dx * move_amount
        self.y += dy * move_amount
        
        # 更新角度
        if abs(dx) > 0.01 or abs(dy) > 0.01:
            target_angle = math.atan2(dy, dx)
            angle_diff = target_angle - self.angle
            while angle_diff > math.pi:
                angle_diff -= 2 * math.pi
            while angle_diff < -math.pi:
                angle_diff += 2 * math.pi
            self.angle += angle_diff * 0.05
            
    def _update_hunt(self, dt, player_shark):
        """狩猎模式（野生鲨鱼）"""
        if player_shark is None:
            self._update_wander(dt)
            return
            
        # 计算距离
        dist = calculate_distance(self.x, self.y, player_shark.x, player_shark.y)
        
        # 检查是否进入追击范围且等级足够高
        if dist < AGGRO_DISTANCE and self.level > player_shark.level:
            self.is_aggroed = True
            
            # 追击玩家
            dx = player_shark.x - self.x
            dy = player_shark.y - self.y
            
            if dist > 0:
                dx /= dist
                dy /= dist
                
            # 追击时速度稍快
            move_amount = self.speed * 1.2 * dt / 16.67
            self.x += dx * move_amount
            self.y += dy * move_amount
            
            # 更新朝向
            if dx > 0.1:
                self.facing_right = True
            elif dx < -0.1:
                self.facing_right = False
                
            # 更新角度
            if abs(dx) > 0.01 or abs(dy) > 0.01:
                target_angle = math.atan2(dy, dx)
                angle_diff = target_angle - self.angle
                while angle_diff > math.pi:
                    angle_diff -= 2 * math.pi
                while angle_diff < -math.pi:
                    angle_diff += 2 * math.pi
                self.angle += angle_diff * 0.1
        else:
            self.is_aggroed = False
            # 正常游荡
            self._update_wander(dt)
            
    def can_eat_player(self, player_level):
        """
        检查是否能吃掉玩家
        :param player_level: 玩家等级
        :return: 是否能吃掉玩家
        """
        return self.level > player_level
        
    def can_be_eaten_by(self, player_level):
        """
        检查是否能被玩家吃掉
        :param player_level: 玩家等级
        :return: 是否能被吃掉
        """
        return self.level <= player_level
        
    def get_collision_radius(self):
        """
        获取碰撞检测半径
        :return: 碰撞半径
        """
        return self.size * 0.8
        
    def is_off_screen(self):
        """
        检查是否已经移出屏幕
        :return: 是否在屏幕外
        """
        margin = self.size * 2
        return (self.x < -margin or self.x > SCREEN_WIDTH + margin or
                self.y < -margin or self.y > SCREEN_HEIGHT + margin)
                
    def take_damage(self, damage):
        """
        受到伤害
        :param damage: 伤害值
        :return: 是否死亡
        """
        self.health -= damage
        return self.health <= 0
        
    def update_edibility(self, player_level):
        """
        更新可食用状态（改变渲染颜色）
        :param player_level: 玩家等级
        """
        self.is_edible = self.can_be_eaten_by(player_level)
        if self.is_edible:
            # 可食用时，颜色偏向绿色
            r = min(255, self.color[0] + 50)
            g = min(255, self.color[1] + 100)
            b = max(0, self.color[2] - 50)
            self.render_color = (r, g, b)
        else:
            # 不可食用时，颜色偏向红色
            r = min(255, self.color[0] + 100)
            g = max(0, self.color[1] - 50)
            b = max(0, self.color[2] - 50)
            self.render_color = (r, g, b)
            
    def draw(self, surface):
        """
        绘制生物
        :param surface: 绘制表面
        """
        # 根据生物类型调用不同的绘制函数
        if self.creature_type in ["small_fish", "medium_fish", "piranha"]:
            draw_fish(surface, self.x, self.y, self.size, self.angle, 
                      self.render_color, self.facing_right)
        elif self.creature_type == "turtle":
            draw_turtle(surface, self.x, self.y, self.size, self.angle, self.render_color)
        elif self.creature_type == "whale":
            draw_whale(surface, self.x, self.y, self.size, self.angle, 
                       self.render_color, self.facing_right)
        elif self.creature_type == "wild_shark":
            # 野生鲨鱼用鲨鱼绘制函数 - 不再使用 facing_right，只用 angle
            draw_shark(surface, self.x, self.y, self.size, self.angle, self.render_color)
            
            # 如果正在追击玩家，绘制警告指示器
            if self.is_aggroed:
                # 在鲨鱼上方绘制红色感叹号
                warning_x = self.x
                warning_y = self.y - self.size - 10
                pygame.draw.circle(surface, RED, (int(warning_x), int(warning_y)), 5)


class CreatureManager:
    """生物管理器"""
    
    def __init__(self):
        """初始化生物管理器"""
        self.creatures = []
        self.spawn_timer = 0
        self.base_spawn_interval = 1000
        self.min_spawn_interval = 300
        
        self.current_zone_key = "shallow_coral"
        self.zone_creature_weights = self._get_default_weights()
        
    def _get_default_weights(self):
        """
        获取默认生物权重
        :return: 权重字典
        """
        weights = {}
        for creature_type, config in CREATURE_TYPES.items():
            weights[creature_type] = config["spawn_chance"]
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
            creature_weights = zone_config.get("creature_weights", None)
            
            if creature_weights:
                self.zone_creature_weights = creature_weights.copy()
            else:
                self.zone_creature_weights = self._get_default_weights()
        except:
            self.zone_creature_weights = self._get_default_weights()
        
    def update(self, dt, player_shark):
        """
        更新所有生物
        :param dt: 时间增量
        :param player_shark: 玩家鲨鱼对象
        """
        self.spawn_timer += dt
        
        current_interval = max(
            self.min_spawn_interval,
            self.base_spawn_interval - player_shark.level * 100
        )
        
        if self.spawn_timer >= current_interval:
            self.spawn_timer = 0
            self._spawn_creature(player_shark.level)
            
        for creature in self.creatures[:]:
            creature.update(dt, player_shark)
            creature.update_edibility(player_shark.level)
            
            if creature.is_off_screen():
                self.creatures.remove(creature)
                
    def _spawn_creature(self, player_level):
        """
        生成新生物（使用海域特定权重）
        :param player_level: 玩家等级
        """
        types = []
        weights = []
        
        for creature_type, weight in self.zone_creature_weights.items():
            if weight > 0:
                types.append(creature_type)
                weights.append(weight)
                
        if not types:
            types = list(CREATURE_TYPES.keys())
            weights = [config["spawn_chance"] for config in CREATURE_TYPES.values()]
        
        total = sum(weights)
        if total > 0:
            weights = [w / total for w in weights]
        else:
            weights = [1.0 / len(types) for _ in types]
        
        selected = random.choices(types, weights=weights, k=1)[0]
        
        if selected == "wild_shark":
            level_choices = []
            level_weights = []
            
            for level_diff in range(-3, 4):
                level = player_level + level_diff
                if 1 <= level <= 10:
                    level_choices.append(level)
                    
                    if self.current_zone_key == "volcano":
                        if level_diff >= 0:
                            weight = 0.35
                        else:
                            weight = 0.15
                    elif self.current_zone_key == "deep_trench":
                        if level_diff >= 0:
                            weight = 0.25
                        else:
                            weight = 0.2
                    else:
                        if level_diff <= 0:
                            weight = 0.3
                        elif level_diff == 1:
                            weight = 0.2
                        elif level_diff == 2:
                            weight = 0.15
                        else:
                            weight = 0.1
                    level_weights.append(weight)
                    
            total_level = sum(level_weights)
            level_weights = [w / total_level for w in level_weights]
            
            selected_level = random.choices(level_choices, weights=level_weights, k=1)[0]
            
            creature = Creature("wild_shark", level=selected_level)
        else:
            creature = Creature(selected)
            
        self.creatures.append(creature)
        
    def check_collisions(self, player_shark):
        """
        检查与玩家的碰撞
        :param player_shark: 玩家鲨鱼对象
        :return: (被吃掉的生物列表, 造成伤害的生物列表)
        """
        eaten_creatures = []
        damaging_creatures = []
        
        player_radius = player_shark.get_collision_radius()
        
        for creature in self.creatures[:]:
            creature_radius = creature.get_collision_radius()
            dist = calculate_distance(player_shark.x, player_shark.y, creature.x, creature.y)
            
            # 检查碰撞
            if dist < player_radius + creature_radius:
                if creature.can_be_eaten_by(player_shark.level):
                    # 可以吃掉
                    eaten_creatures.append(creature)
                    self.creatures.remove(creature)
                else:
                    # 会受伤
                    if creature.damage > 0:
                        # 检查攻击冷却（主要用于野生鲨鱼）
                        if creature.attack_cooldown <= 0:
                            damaging_creatures.append(creature)
                            creature.attack_cooldown = ATTACK_COOLDOWN
                            
        return eaten_creatures, damaging_creatures
        
    def draw(self, surface):
        """
        绘制所有生物
        :param surface: 绘制表面
        """
        for creature in self.creatures:
            creature.draw(surface)
            
    def clear(self):
        """清空所有生物"""
        self.creatures.clear()
