"""
鲨鱼类模块
包含玩家控制的鲨鱼的所有属性和行为
"""
import pygame
import math
from constants import (
    SHARK_BASE_HEALTH,
    SHARK_BASE_HUNGER,
    SHARK_BASE_SPEED,
    SHARK_BASE_SIZE,
    SHARK_HUNGER_DECAY,
    SHARK_HUNGER_CRITICAL,
    SHARK_HEALTH_DECAY_WHEN_HUNGRY,
    SHARK_SPRINT_COST,
    SHARK_SPRINT_MULTIPLIER,
    SHARK_INVINCIBLE_TIME,
    SHARK_FLASH_INTERVAL,
    LEVEL_MAX,
    EXP_BASE,
    EXP_MULTIPLIER,
    SIZE_GROWTH_PER_LEVEL,
    SPEED_GROWTH_PER_LEVEL,
    HEALTH_GROWTH_PER_LEVEL,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    DARK_BLUE,
    LIGHT_BLUE,
    clamp,
    calculate_angle,
    draw_shark,
)


class PlayerShark:
    """玩家控制的鲨鱼类"""
    
    def __init__(self, x, y):
        """
        初始化鲨鱼
        :param x: 初始X坐标
        :param y: 初始Y坐标
        """
        # 基础属性
        self.x = x
        self.y = y
        self.angle = 0  # 移动角度（弧度）
        self.facing_right = True  # 是否面向右边
        
        # 等级系统
        self.level = 1
        self.exp = 0
        self.exp_to_next = EXP_BASE
        
        # 状态属性
        self.health = SHARK_BASE_HEALTH
        self.max_health = SHARK_BASE_HEALTH
        self.hunger = SHARK_BASE_HUNGER
        self.max_hunger = SHARK_BASE_HUNGER
        
        # 移动属性
        self.base_speed = SHARK_BASE_SPEED
        self.current_speed = self.base_speed
        self.size = SHARK_BASE_SIZE
        
        # 冲刺相关
        self.is_sprinting = False
        self.sprint_multiplier = SHARK_SPRINT_MULTIPLIER
        
        # 无敌状态
        self.is_invincible = False
        self.invincible_timer = 0
        self.flash_timer = 0
        self.is_flashing = False
        
        # 临时效果
        self.temporary_speed_boost = 1.0
        self.speed_boost_timer = 0
        self.temporary_invincible = False
        self.temporary_invincible_timer = 0
        self.double_score = False
        self.double_score_timer = 0
        
        # 移动方向输入
        self.move_direction = pygame.math.Vector2(0, 0)
        self.is_moving_with_keyboard = False
        self.is_moving_with_mouse = False
        self.mouse_target = None
        
        # 受伤效果
        self.hurt_timer = 0
        self.hurt_flash_interval = 100  # 受伤闪烁间隔
        
    def update(self, dt, keys):
        """
        更新鲨鱼状态
        :param dt: 时间增量（毫秒）
        :param keys: 按键状态
        """
        # 更新无敌状态
        self._update_invincible(dt)
        
        # 更新临时效果
        self._update_temporary_effects(dt)
        
        # 处理移动
        self._handle_movement(dt, keys)
        
        # 处理饥饿
        self._handle_hunger(dt)
        
        # 处理闪烁显示
        self._handle_flashing(dt)
        
    def _update_invincible(self, dt):
        """更新无敌状态"""
        # 普通无敌（受伤后的无敌）
        if self.is_invincible:
            self.invincible_timer -= dt
            if self.invincible_timer <= 0:
                self.is_invincible = False
        
        # 临时无敌（道具效果）
        if self.temporary_invincible:
            self.temporary_invincible_timer -= dt
            if self.temporary_invincible_timer <= 0:
                self.temporary_invincible = False
        
    def _update_temporary_effects(self, dt):
        """更新临时效果"""
        # 速度加成
        if self.speed_boost_timer > 0:
            self.speed_boost_timer -= dt
            if self.speed_boost_timer <= 0:
                self.temporary_speed_boost = 1.0
        
        # 双倍分数
        if self.double_score_timer > 0:
            self.double_score_timer -= dt
            if self.double_score_timer <= 0:
                self.double_score = False
        
    def _handle_movement(self, dt, keys):
        """处理移动逻辑"""
        # 首先检测冲刺（空格）- 在处理移动之前
        # 注意：只有在有移动输入时才会真正应用冲刺
        wants_to_sprint = keys[pygame.K_SPACE] and self.hunger > 0
        
        # 重置移动方向
        dx, dy = 0, 0
        
        # 键盘控制
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            dy -= 1
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            dy += 1
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx -= 1
            self.facing_right = False
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx += 1
            self.facing_right = True
        
        # 检查是否有键盘输入
        self.is_moving_with_keyboard = (dx != 0 or dy != 0)
        
        # 鼠标控制（如果没有键盘输入）
        if not self.is_moving_with_keyboard and self.mouse_target is not None:
            mouse_x, mouse_y = self.mouse_target
            dist_x = mouse_x - self.x
            dist_y = mouse_y - self.y
            dist = math.sqrt(dist_x * dist_x + dist_y * dist_y)
            
            if dist > 5:  # 只有距离足够远时才移动
                dx = dist_x / dist
                dy = dist_y / dist
                self.is_moving_with_mouse = True
                
                # 更新朝向
                if dx > 0:
                    self.facing_right = True
                elif dx < 0:
                    self.facing_right = False
            else:
                self.is_moving_with_mouse = False
                # 到达目标位置，清除鼠标目标
                self.mouse_target = None
        else:
            self.is_moving_with_mouse = False
        
        # 检查是否需要移动
        is_moving = self.is_moving_with_keyboard or self.is_moving_with_mouse
        
        if is_moving:
            # 规范化方向向量
            length = math.sqrt(dx * dx + dy * dy)
            if length > 0:
                dx /= length
                dy /= length
            
            # 计算实际速度
            speed_multiplier = 1.0
            
            # 冲刺
            self.is_sprinting = wants_to_sprint
            if self.is_sprinting:
                speed_multiplier *= self.sprint_multiplier
                # 消耗饥饿值
                self.hunger = max(0, self.hunger - SHARK_SPRINT_COST * dt / 16.67)
            else:
                self.is_sprinting = False
            
            # 临时速度加成
            speed_multiplier *= self.temporary_speed_boost
            
            # 最终速度
            actual_speed = self.current_speed * speed_multiplier
            
            # 计算移动距离
            move_amount = actual_speed * dt / 16.67
            new_x = self.x + dx * move_amount
            new_y = self.y + dy * move_amount
            
            # 更新位置（限制在屏幕内）
            self.x = clamp(new_x, self.size, SCREEN_WIDTH - self.size)
            self.y = clamp(new_y, self.size, SCREEN_HEIGHT - self.size)
            
            # 更新朝向角度（用于绘图时的轻微旋转效果）
            if abs(dx) > 0.01 or abs(dy) > 0.01:
                target_angle = math.atan2(dy, dx)
                # 平滑过渡角度
                angle_diff = target_angle - self.angle
                # 处理角度环绕
                while angle_diff > math.pi:
                    angle_diff -= 2 * math.pi
                while angle_diff < -math.pi:
                    angle_diff += 2 * math.pi
                self.angle += angle_diff * 0.1
        else:
            # 没有移动时，重置冲刺状态
            self.is_sprinting = False
        
    def _handle_hunger(self, dt):
        """处理饥饿值"""
        # 饥饿值持续下降
        self.hunger = max(0, self.hunger - SHARK_HUNGER_DECAY * dt / 16.67)
        
        # 饥饿到一定程度会掉血
        if self.hunger <= 0:
            self.health = max(0, self.health - SHARK_HEALTH_DECAY_WHEN_HUNGRY * dt / 16.67)
            
    def _handle_flashing(self, dt):
        """处理闪烁效果"""
        if self.is_invincible or self.temporary_invincible or self.hurt_timer > 0:
            self.flash_timer += dt
            if self.flash_timer >= SHARK_FLASH_INTERVAL:
                self.flash_timer = 0
                self.is_flashing = not self.is_flashing
        else:
            self.is_flashing = False
            
        # 受伤闪烁计时器
        if self.hurt_timer > 0:
            self.hurt_timer -= dt
            
    def set_mouse_target(self, pos):
        """
        设置鼠标目标位置
        :param pos: 鼠标位置 (x, y)
        """
        self.mouse_target = pos
        
    def clear_mouse_target(self):
        """清除鼠标目标"""
        self.mouse_target = None
        self.is_moving_with_mouse = False
        
    def take_damage(self, damage):
        """
        受到伤害
        :param damage: 伤害值
        :return: 是否实际造成了伤害
        """
        # 无敌状态不受伤
        if self.is_invincible or self.temporary_invincible:
            return False
            
        # 扣除血量
        self.health = max(0, self.health - damage)
        
        # 设置无敌时间
        self.is_invincible = True
        self.invincible_timer = SHARK_INVINCIBLE_TIME
        
        # 受伤闪烁
        self.hurt_timer = 1000
        
        return True
        
    def eat_creature(self, creature):
        """
        吃生物
        :param creature: 被吃的生物
        :return: 获取的分数和经验
        """
        # 恢复饥饿值
        hunger_restore = creature.level * 5
        self.hunger = min(self.max_hunger, self.hunger + hunger_restore)
        
        # 增加经验
        exp_gained = creature.exp
        score_gained = creature.score
        
        return score_gained, exp_gained
        
    def add_exp(self, exp):
        """
        增加经验值
        :param exp: 经验值
        :return: 是否升级
        """
        self.exp += exp
        has_leveled_up = False
        
        # 检查是否升级
        while self.exp >= self.exp_to_next and self.level < LEVEL_MAX:
            self.exp -= self.exp_to_next
            self.level += 1
            self.exp_to_next = int(self.exp_to_next * EXP_MULTIPLIER)
            
            # 升级时的属性提升
            self._apply_level_up()
            has_leveled_up = True
            
        return has_leveled_up
        
    def _apply_level_up(self):
        """应用升级效果"""
        # 体型变大
        self.size = SHARK_BASE_SIZE + (self.level - 1) * SIZE_GROWTH_PER_LEVEL
        
        # 速度提升
        self.base_speed = SHARK_BASE_SPEED + (self.level - 1) * SPEED_GROWTH_PER_LEVEL
        self.current_speed = self.base_speed
        
        # 血量上限提升并恢复满
        self.max_health = SHARK_BASE_HEALTH + (self.level - 1) * HEALTH_GROWTH_PER_LEVEL
        self.health = self.max_health
        
        # 饥饿值恢复满
        self.hunger = self.max_hunger
        
    def use_powerup(self, powerup_type, duration=0):
        """
        使用道具
        :param powerup_type: 道具类型
        :param duration: 持续时间（毫秒），0表示即时效果
        """
        if powerup_type == "restore_hunger":
            # 恢复50%饥饿值
            restore_amount = self.max_hunger * 0.5
            self.hunger = min(self.max_hunger, self.hunger + restore_amount)
            
        elif powerup_type == "restore_health":
            # 恢复30%血量
            restore_amount = self.max_health * 0.3
            self.health = min(self.max_health, self.health + restore_amount)
            
        elif powerup_type == "invincible":
            # 临时无敌
            self.temporary_invincible = True
            self.temporary_invincible_timer = duration
            
        elif powerup_type == "double_score":
            # 双倍分数
            self.double_score = True
            self.double_score_timer = duration
            
        elif powerup_type == "speed":
            # 临时加速（50%速度提升）
            self.temporary_speed_boost = 1.5
            self.speed_boost_timer = duration
            
    def get_collision_radius(self):
        """
        获取碰撞检测半径
        :return: 碰撞半径
        """
        return self.size * 0.8
        
    def is_alive(self):
        """
        检查鲨鱼是否存活
        :return: 是否存活
        """
        return self.health > 0
        
    def draw(self, surface):
        """
        绘制鲨鱼
        :param surface: 绘制表面
        """
        # 决定颜色
        if self.is_flashing:
            # 闪烁时用更亮的颜色（pygame.draw不支持alpha，所以用RGB）
            if self.hurt_timer > 0:
                # 受伤闪烁：偏红
                color = (255, 150, 150)
            else:
                # 普通闪烁：偏白
                color = (200, 200, 255)
        else:
            # 正常颜色（根据等级变化，使头部颜色不同以区分前后）
            blue_value = max(40, 80 - self.level * 3)
            color = (blue_value, blue_value, blue_value + 50)
        
        # 绘制鲨鱼
        draw_shark(surface, self.x, self.y, self.size, self.angle, color, self.facing_right)
        
        # 无敌状态下绘制光环
        if self.temporary_invincible:
            # 绘制闪烁的光环
            flash_alpha = 50 + 50 * math.sin(pygame.time.get_ticks() * 0.01)
            # 这里简化处理，实际可以用更复杂的效果
            pass
            
        # 临时加速状态下绘制轨迹
        if self.temporary_speed_boost > 1.0:
            # 绘制速度线
            pass
            
    def get_remaining_effects(self):
        """
        获取剩余效果信息
        :return: 效果列表 [(名称, 剩余时间), ...]
        """
        effects = []
        
        if self.temporary_invincible:
            effects.append(("无敌", self.temporary_invincible_timer))
            
        if self.double_score:
            effects.append(("双倍分数", self.double_score_timer))
            
        if self.temporary_speed_boost > 1.0:
            effects.append(("加速", self.speed_boost_timer))
            
        return effects
