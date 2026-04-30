"""
UI模块
包含游戏界面的所有UI组件：血条、饥饿条、经验条、分数显示等
"""
import pygame
import math
from constants import (
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    UI_FONT_SIZE,
    UI_MARGIN,
    BAR_WIDTH,
    BAR_HEIGHT,
    WHITE,
    BLACK,
    RED,
    GREEN,
    ORANGE,
    YELLOW,
    DARK_BLUE,
    LIGHT_BLUE,
    GRAY,
    PURPLE,
    CYAN,
    GOLD,
    SHARK_HUNGER_CRITICAL,
    ZONE_TYPES,
)


class BaseBar:
    """进度条基类"""
    
    def __init__(self, x, y, width, height, max_value, label, color, background_color):
        """
        初始化进度条
        :param x, y: 位置
        :param width, height: 尺寸
        :param max_value: 最大值
        :param label: 标签文本
        :param color: 填充颜色
        :param background_color: 背景颜色
        """
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.max_value = max_value
        self.current_value = max_value
        self.label = label
        self.color = color
        self.background_color = background_color
        
        # 动画效果
        self.display_value = max_value  # 用于平滑过渡的显示值
        self.animation_speed = 0.1
        
    def update(self, current_value, max_value=None):
        """
        更新进度条值
        :param current_value: 当前值
        :param max_value: 新的最大值（可选）
        """
        if max_value is not None:
            self.max_value = max_value
        self.current_value = current_value
        
    def _update_animation(self, dt):
        """
        更新动画效果
        :param dt: 时间增量
        """
        # 平滑过渡到当前值
        diff = self.current_value - self.display_value
        if abs(diff) > 0.01:
            self.display_value += diff * self.animation_speed
        else:
            self.display_value = self.current_value
            
    def draw(self, surface, font, dt):
        """
        绘制进度条
        :param surface: 绘制表面
        :param font: 字体对象
        :param dt: 时间增量
        """
        self._update_animation(dt)
        
        # 绘制背景
        pygame.draw.rect(
            surface,
            self.background_color,
            (self.x, self.y, self.width, self.height),
            border_radius=5
        )
        
        # 绘制边框
        pygame.draw.rect(
            surface,
            WHITE,
            (self.x, self.y, self.width, self.height),
            2,
            border_radius=5
        )
        
        # 计算填充宽度
        ratio = self.display_value / self.max_value if self.max_value > 0 else 0
        fill_width = int(self.width * ratio)
        
        # 绘制填充
        if fill_width > 0:
            pygame.draw.rect(
                surface,
                self.color,
                (self.x + 2, self.y + 2, fill_width - 4, self.height - 4),
                border_radius=3
            )
            
        # 绘制标签
        label_text = font.render(self.label, True, WHITE)
        label_rect = label_text.get_rect()
        label_rect.midleft = (self.x - 5, self.y + self.height // 2)
        surface.blit(label_text, label_rect)
        
        # 绘制数值
        value_text = font.render(
            f"{int(self.display_value)}/{int(self.max_value)}",
            True, WHITE
        )
        value_rect = value_text.get_rect()
        value_rect.midright = (self.x + self.width + 5, self.y + self.height // 2)
        surface.blit(value_text, value_rect)


class HealthBar(BaseBar):
    """血条"""
    
    def __init__(self, x, y, width, height, max_health):
        """
        初始化血条
        :param x, y: 位置
        :param width, height: 尺寸
        :param max_health: 最大血量
        """
        super().__init__(
            x, y, width, height,
            max_value=max_health,
            label="生命",
            color=RED,
            background_color=(50, 0, 0)
        )
        
    def update(self, current_health, max_health=None):
        """
        更新血条
        :param current_health: 当前血量
        :param max_health: 新的最大血量（可选）
        """
        super().update(current_health, max_health)
        
        # 根据血量调整颜色
        ratio = self.current_value / self.max_value if self.max_value > 0 else 0
        if ratio > 0.5:
            self.color = GREEN  # 绿色：健康
        elif ratio > 0.25:
            self.color = YELLOW  # 黄色：警告
        else:
            self.color = RED  # 红色：危险


class HungerBar(BaseBar):
    """饥饿条"""
    
    def __init__(self, x, y, width, height, max_hunger):
        """
        初始化饥饿条
        :param x, y: 位置
        :param width, height: 尺寸
        :param max_hunger: 最大饥饿值
        """
        super().__init__(
            x, y, width, height,
            max_value=max_hunger,
            label="饥饿",
            color=ORANGE,
            background_color=(80, 40, 0)
        )
        
    def update(self, current_hunger, max_hunger=None):
        """
        更新饥饿条
        :param current_hunger: 当前饥饿值
        :param max_hunger: 新的最大饥饿值（可选）
        """
        super().update(current_hunger, max_hunger)
        
        # 根据饥饿值调整颜色
        ratio = self.current_value / self.max_value if self.max_value > 0 else 0
        if ratio > 0.5:
            self.color = ORANGE  # 橙色：正常
        elif ratio > 0.2:
            self.color = YELLOW  # 黄色：饥饿
        else:
            self.color = RED  # 红色：极度饥饿


class ExperienceBar(BaseBar):
    """经验条"""
    
    def __init__(self, x, y, width, height, exp_to_next):
        """
        初始化经验条
        :param x, y: 位置
        :param width, height: 尺寸
        :param exp_to_next: 升级所需经验
        """
        super().__init__(
            x, y, width, height,
            max_value=exp_to_next,
            label="经验",
            color=CYAN,
            background_color=(0, 30, 60)
        )
        
    def update(self, current_exp, exp_to_next=None):
        """
        更新经验条
        :param current_exp: 当前经验
        :param exp_to_next: 新的升级所需经验（可选）
        """
        super().update(current_exp, exp_to_next)


class GameUI:
    """游戏主UI类"""
    
    def __init__(self):
        """初始化游戏UI"""
        # 字体
        self.font = None
        self.large_font = None
        self.title_font = None
        
        # UI组件位置
        bar_start_x = 120
        bar_start_y = 20
        bar_spacing = 30
        
        # 进度条（初始值会在游戏中更新）
        self.health_bar = HealthBar(
            bar_start_x, bar_start_y,
            BAR_WIDTH, BAR_HEIGHT, 100
        )
        
        self.hunger_bar = HungerBar(
            bar_start_x, bar_start_y + bar_spacing,
            BAR_WIDTH, BAR_HEIGHT, 100
        )
        
        self.experience_bar = ExperienceBar(
            bar_start_x, bar_start_y + bar_spacing * 2,
            BAR_WIDTH, BAR_HEIGHT, 50
        )
        
        # 分数显示
        self.score = 0
        self.high_score = 0
        
        # 等级显示
        self.level = 1
        
        # 临时效果显示
        self.active_effects = []
        
        # 屏幕震动效果
        self.screen_shake = 0
        self.screen_shake_intensity = 0
        
        # 闪光效果
        self.flash_effect = 0  # 吞噬闪光
        self.upgrade_flash = 0  # 升级闪光
        
        # 受伤闪光
        self.hurt_flash = 0
        
        # 海域相关
        self.current_zone_key = "shallow_coral"
        self.current_zone_name = "浅海珊瑚区"
        self.is_safe_zone = True
        self.damage_per_second = 0
        self.visibility_radius = 0
        
        # 海域描述
        self.zone_description = "新手安全区，小鱼丰富，障碍物稀少"
        
    def update_zone_info(self, zone_key):
        """
        更新海域信息
        :param zone_key: 海域键名
        """
        self.current_zone_key = zone_key
        
        if zone_key in ZONE_TYPES:
            zone_config = ZONE_TYPES[zone_key]
            self.current_zone_name = zone_config.get("name", "未知海域")
            self.is_safe_zone = zone_config.get("is_safe", False)
            self.damage_per_second = zone_config.get("damage_per_second", 0)
            self.visibility_radius = zone_config.get("visibility_radius", 0)
            self.zone_description = zone_config.get("description", "")
            
    def init_fonts(self):
        """初始化字体 - 使用支持中文的字体"""
        # 尝试多种中文字体
        chinese_fonts = [
            "microsoftyahei",  # 微软雅黑
            "simhei",           # 黑体
            "simsun",           # 宋体
            "msyh",             # 微软雅黑简写
            "pingfang",         # 苹方（Mac）
            "stkaiti",          # 楷体
        ]
        
        font_loaded = False
        
        # 尝试加载中文字体
        for font_name in chinese_fonts:
            try:
                self.font = pygame.font.SysFont(font_name, UI_FONT_SIZE)
                self.large_font = pygame.font.SysFont(font_name, UI_FONT_SIZE * 2)
                self.title_font = pygame.font.SysFont(font_name, UI_FONT_SIZE * 3)
                
                # 测试是否能渲染中文
                test_surface = self.font.render("测试", True, (255, 255, 255))
                if test_surface.get_width() > 0:
                    font_loaded = True
                    print(f"已加载字体: {font_name}")
                    break
            except:
                continue
        
        # 如果没有加载到中文字体，尝试使用默认字体
        if not font_loaded:
            try:
                # 尝试使用 pygame 默认字体（可能不支持中文）
                self.font = pygame.font.Font(None, UI_FONT_SIZE)
                self.large_font = pygame.font.Font(None, UI_FONT_SIZE * 2)
                self.title_font = pygame.font.Font(None, UI_FONT_SIZE * 3)
                print("警告: 未找到中文字体，使用默认字体（中文可能显示为方框）")
            except:
                # 最后的备选方案
                self.font = pygame.font.SysFont("arial", UI_FONT_SIZE)
                self.large_font = pygame.font.SysFont("arial", UI_FONT_SIZE * 2)
                self.title_font = pygame.font.SysFont("arial", UI_FONT_SIZE * 3)
                print("警告: 使用 Arial 字体（中文可能显示为方框）")
            
    def update_from_player(self, player):
        """
        从玩家对象更新UI
        :param player: 玩家鲨鱼对象
        """
        # 更新进度条
        self.health_bar.update(player.health, player.max_health)
        self.hunger_bar.update(player.hunger, player.max_hunger)
        self.experience_bar.update(player.exp, player.exp_to_next)
        
        # 更新等级
        self.level = player.level
        
        # 更新临时效果
        self.active_effects = player.get_remaining_effects()
        
    def update_score(self, score, high_score):
        """
        更新分数
        :param score: 当前分数
        :param high_score: 最高分
        """
        self.score = score
        self.high_score = high_score
        
    def trigger_flash(self, flash_type="eat"):
        """
        触发闪光效果
        :param flash_type: 闪光类型 ("eat", "upgrade", "hurt")
        """
        if flash_type == "eat":
            self.flash_effect = 300  # 毫秒
        elif flash_type == "upgrade":
            self.upgrade_flash = 500
        elif flash_type == "hurt":
            self.hurt_flash = 200
            
    def trigger_screen_shake(self, intensity=5, duration=200):
        """
        触发屏幕震动
        :param intensity: 震动强度
        :param duration: 持续时间（毫秒）
        """
        self.screen_shake = duration
        self.screen_shake_intensity = intensity
        
    def _update_effects(self, dt):
        """
        更新特效
        :param dt: 时间增量
        """
        # 更新闪光效果
        if self.flash_effect > 0:
            self.flash_effect -= dt
        if self.upgrade_flash > 0:
            self.upgrade_flash -= dt
        if self.hurt_flash > 0:
            self.hurt_flash -= dt
            
        # 更新屏幕震动
        if self.screen_shake > 0:
            self.screen_shake -= dt
            
    def _get_shake_offset(self):
        """
        获取屏幕震动偏移
        :return: (offset_x, offset_y)
        """
        if self.screen_shake <= 0:
            return (0, 0)
            
        # 计算震动幅度（随时间衰减）
        ratio = self.screen_shake / 200  # 假设基础持续时间为200ms
        intensity = self.screen_shake_intensity * ratio
        
        # 随机偏移
        import random
        offset_x = random.uniform(-intensity, intensity)
        offset_y = random.uniform(-intensity, intensity)
        
        return (offset_x, offset_y)
        
    def draw_game_ui(self, surface, dt):
        """
        绘制游戏中UI
        :param surface: 绘制表面
        :param dt: 时间增量
        """
        self._update_effects(dt)
        
        # 获取震动偏移
        shake_x, shake_y = self._get_shake_offset()
        
        # 绘制进度条
        self.health_bar.draw(surface, self.font, dt)
        self.hunger_bar.draw(surface, self.font, dt)
        self.experience_bar.draw(surface, self.font, dt)
        
        # 绘制海域信息
        self._draw_zone_info(surface, shake_x, shake_y)
        
        # 绘制等级
        level_text = self.large_font.render(f"等级 {self.level}", True, YELLOW)
        level_rect = level_text.get_rect()
        level_rect.topright = (SCREEN_WIDTH - 20 + shake_x, 20 + shake_y)
        surface.blit(level_text, level_rect)
        
        # 绘制分数
        score_text = self.font.render(f"分数: {int(self.score)}", True, WHITE)
        score_rect = score_text.get_rect()
        score_rect.topright = (SCREEN_WIDTH - 20 + shake_x, 60 + shake_y)
        surface.blit(score_text, score_rect)
        
        # 绘制最高分
        high_score_text = self.font.render(f"最高分: {int(self.high_score)}", True, GOLD)
        high_score_rect = high_score_text.get_rect()
        high_score_rect.topright = (SCREEN_WIDTH - 20 + shake_x, 85 + shake_y)
        surface.blit(high_score_text, high_score_rect)
        
        # 绘制临时效果
        if self.active_effects:
            effect_y = 120 + shake_y
            for effect_name, remaining_time in self.active_effects:
                # 确定效果颜色
                if effect_name == "无敌":
                    color = PURPLE
                elif effect_name == "双倍分数":
                    color = GOLD
                elif effect_name == "加速":
                    color = CYAN
                else:
                    color = WHITE
                    
                seconds = remaining_time / 1000
                effect_text = self.font.render(f"{effect_name}: {seconds:.1f}s", True, color)
                effect_rect = effect_text.get_rect()
                effect_rect.topright = (SCREEN_WIDTH - 20 + shake_x, effect_y)
                surface.blit(effect_text, effect_rect)
                effect_y += 25
                
        # 绘制闪光效果
        self._draw_flash_effects(surface)
        
    def _draw_zone_info(self, surface, shake_x=0, shake_y=0):
        """
        绘制海域信息
        :param surface: 绘制表面
        :param shake_x: 震动偏移X
        :param shake_y: 震动偏移Y
        """
        if self.is_safe_zone:
            zone_label = f"★ {self.current_zone_name} ★"
            zone_color = GOLD
        else:
            zone_label = f"⚠ {self.current_zone_name}"
            zone_color = (255, 100, 100)
            
        zone_text = self.font.render(zone_label, True, zone_color)
        zone_rect = zone_text.get_rect()
        zone_rect.centerx = SCREEN_WIDTH // 2 + shake_x
        zone_rect.top = 15 + shake_y
        
        bg_rect = pygame.Rect(
            zone_rect.left - 10,
            zone_rect.top - 5,
            zone_rect.width + 20,
            zone_rect.height + 10
        )
        
        bg_surface = pygame.Surface((bg_rect.width, bg_rect.height), pygame.SRCALPHA)
        bg_surface.fill((0, 0, 0, 150))
        surface.blit(bg_surface, (bg_rect.left, bg_rect.top))
        
        surface.blit(zone_text, zone_rect)
        
        if self.damage_per_second > 0:
            damage_text = self.font.render(f"环境伤害: -{self.damage_per_second}/秒", True, (255, 50, 50))
            damage_rect = damage_text.get_rect()
            damage_rect.centerx = SCREEN_WIDTH // 2 + shake_x
            damage_rect.top = zone_rect.bottom + 5 + shake_y
            surface.blit(damage_text, damage_rect)
            
        if self.visibility_radius > 0:
            fog_text = self.font.render(f"视野受限: {self.visibility_radius}像素", True, (150, 150, 255))
            fog_rect = fog_text.get_rect()
            fog_rect.centerx = SCREEN_WIDTH // 2 + shake_x
            if self.damage_per_second > 0:
                fog_rect.top = zone_rect.bottom + 30 + shake_y
            else:
                fog_rect.top = zone_rect.bottom + 5 + shake_y
            surface.blit(fog_text, fog_rect)
        
    def _draw_flash_effects(self, surface):
        """
        绘制闪光效果
        :param surface: 绘制表面
        """
        # 吞噬闪光（白色）
        if self.flash_effect > 0:
            alpha = int(255 * (self.flash_effect / 300))
            flash_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            flash_surface = flash_surface.convert_alpha()
            # 使用 RGB 颜色填充，然后设置 alpha
            flash_surface.fill((255, 255, 255))
            flash_surface.set_alpha(alpha)
            surface.blit(flash_surface, (0, 0))
            
        # 升级闪光（金色/彩色）
        if self.upgrade_flash > 0:
            alpha = int(200 * (self.upgrade_flash / 500))
            flash_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            flash_surface = flash_surface.convert_alpha()
            # 使用 RGB 颜色
            color = (
                min(255, 255),
                min(255, 200 + int(55 * (self.upgrade_flash / 500))),
                min(255, 100 + int(100 * (self.upgrade_flash / 500)))
            )
            flash_surface.fill(color)
            flash_surface.set_alpha(alpha)
            surface.blit(flash_surface, (0, 0))
            
        # 受伤闪光（红色）
        if self.hurt_flash > 0:
            alpha = int(150 * (self.hurt_flash / 200))
            flash_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            flash_surface = flash_surface.convert_alpha()
            flash_surface.fill((255, 0, 0))
            flash_surface.set_alpha(alpha)
            surface.blit(flash_surface, (0, 0))
            
    def draw_main_menu(self, surface, high_score):
        """
        绘制主菜单
        :param surface: 绘制表面
        :param high_score: 最高分
        """
        # 半透明背景 - 使用 fill 和 set_alpha
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay = overlay.convert_alpha()
        overlay.fill((0, 0, 0))
        overlay.set_alpha(180)
        surface.blit(overlay, (0, 0))
        
        # 标题
        title = self.title_font.render("饥饿鲨鱼", True, YELLOW)
        title_rect = title.get_rect()
        title_rect.centerx = SCREEN_WIDTH // 2
        title_rect.centery = SCREEN_HEIGHT // 2 - 150
        surface.blit(title, title_rect)
        
        # 副标题
        subtitle = self.font.render("控制鲨鱼在海中觅食，躲避危险！", True, LIGHT_BLUE)
        subtitle_rect = subtitle.get_rect()
        subtitle_rect.centerx = SCREEN_WIDTH // 2
        subtitle_rect.centery = SCREEN_HEIGHT // 2 - 80
        surface.blit(subtitle, subtitle_rect)
        
        # 操作说明
        instructions = [
            "方向键 / WASD: 移动",
            "鼠标点击: 移动到目标位置",
            "空格键: 冲刺（消耗饥饿值）",
            "P / ESC: 暂停游戏",
        ]
        
        for i, text in enumerate(instructions):
            inst_text = self.font.render(text, True, WHITE)
            inst_rect = inst_text.get_rect()
            inst_rect.centerx = SCREEN_WIDTH // 2
            inst_rect.centery = SCREEN_HEIGHT // 2 - 20 + i * 30
            surface.blit(inst_text, inst_rect)
            
        # 最高分
        high_text = self.font.render(f"最高分: {high_score}", True, GOLD)
        high_rect = high_text.get_rect()
        high_rect.centerx = SCREEN_WIDTH // 2
        high_rect.centery = SCREEN_HEIGHT // 2 + 120
        surface.blit(high_text, high_rect)
        
        # 开始提示
        start_text = self.large_font.render("按任意键开始游戏", True, GREEN)
        start_rect = start_text.get_rect()
        start_rect.centerx = SCREEN_WIDTH // 2
        start_rect.centery = SCREEN_HEIGHT // 2 + 180
        surface.blit(start_text, start_rect)
        
    def draw_pause_menu(self, surface):
        """
        绘制暂停菜单
        :param surface: 绘制表面
        """
        # 半透明背景 - 使用 fill 和 set_alpha
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay = overlay.convert_alpha()
        overlay.fill((0, 0, 0))
        overlay.set_alpha(150)
        surface.blit(overlay, (0, 0))
        
        # 暂停标题
        title = self.title_font.render("游戏暂停", True, YELLOW)
        title_rect = title.get_rect()
        title_rect.centerx = SCREEN_WIDTH // 2
        title_rect.centery = SCREEN_HEIGHT // 2 - 50
        surface.blit(title, title_rect)
        
        # 继续提示
        resume_text = self.large_font.render("按 P 或 ESC 继续游戏", True, GREEN)
        resume_rect = resume_text.get_rect()
        resume_rect.centerx = SCREEN_WIDTH // 2
        resume_rect.centery = SCREEN_HEIGHT // 2 + 20
        surface.blit(resume_text, resume_rect)
        
    def draw_game_over(self, surface, score, high_score, is_new_high_score):
        """
        绘制游戏结束界面
        :param surface: 绘制表面
        :param score: 当前分数
        :param high_score: 最高分
        :param is_new_high_score: 是否是新纪录
        """
        # 半透明背景 - 使用 fill 和 set_alpha
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay = overlay.convert_alpha()
        overlay.fill((0, 0, 0))
        overlay.set_alpha(200)
        surface.blit(overlay, (0, 0))
        
        # 游戏结束标题
        title = self.title_font.render("游戏结束", True, RED)
        title_rect = title.get_rect()
        title_rect.centerx = SCREEN_WIDTH // 2
        title_rect.centery = SCREEN_HEIGHT // 2 - 120
        surface.blit(title, title_rect)
        
        # 新纪录提示
        if is_new_high_score:
            new_high_text = self.large_font.render("新纪录！", True, GOLD)
            new_high_rect = new_high_text.get_rect()
            new_high_rect.centerx = SCREEN_WIDTH // 2
            new_high_rect.centery = SCREEN_HEIGHT // 2 - 60
            surface.blit(new_high_text, new_high_rect)
            
        # 当前分数
        score_text = self.large_font.render(f"本次分数: {int(score)}", True, WHITE)
        score_rect = score_text.get_rect()
        score_rect.centerx = SCREEN_WIDTH // 2
        score_rect.centery = SCREEN_HEIGHT // 2
        surface.blit(score_text, score_rect)
        
        # 最高分
        high_text = self.large_font.render(f"最高分: {int(high_score)}", True, GOLD)
        high_rect = high_text.get_rect()
        high_rect.centerx = SCREEN_WIDTH // 2
        high_rect.centery = SCREEN_HEIGHT // 2 + 50
        surface.blit(high_text, high_rect)
        
        # 重新开始提示
        restart_text = self.font.render("按任意键重新开始", True, GREEN)
        restart_rect = restart_text.get_rect()
        restart_rect.centerx = SCREEN_WIDTH // 2
        restart_rect.centery = SCREEN_HEIGHT // 2 + 120
        surface.blit(restart_text, restart_rect)
