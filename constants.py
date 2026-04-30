"""
游戏常量定义模块
包含所有游戏相关的常量配置
"""
import pygame
import math

# 游戏基本参数
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 700
FPS = 60
GAME_TITLE = "饥饿鲨鱼"

# 颜色定义
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
PURPLE = (128, 0, 128)
CYAN = (0, 255, 255)
GRAY = (128, 128, 128)
LIGHT_BLUE = (135, 206, 250)
DARK_BLUE = (0, 0, 139)
DEEP_BLUE = (0, 30, 60)
SEAGREEN = (46, 139, 87)
BROWN = (139, 69, 19)
PINK = (255, 192, 203)
GOLD = (255, 215, 0)
LIGHT_GRAY = (211, 211, 211)

# 海洋背景颜色
OCEAN_COLORS = [
    (0, 50, 80),
    (0, 60, 100),
    (0, 70, 120),
]

# 海域类型定义
ZONE_TYPES = {
    "shallow_coral": {
        "name": "浅海珊瑚区",
        "description": "新手安全区，小鱼丰富，障碍物稀少",
        "is_safe": True,
        "visibility_radius": 0,  # 0表示无迷雾
        "damage_per_second": 0,
        "creature_weights": {
            "small_fish": 0.7,
            "medium_fish": 0.2,
            "turtle": 0.08,
            "piranha": 0.02,
            "whale": 0.0,
            "wild_shark": 0.0,
        },
        "powerup_weights": {
            "hunger": 0.3,
            "health": 0.3,
            "speed": 0.2,
            "invincible": 0.1,
            "double_score": 0.1,
        },
        "background": {
            "top_color": (100, 200, 255),
            "mid_color": (50, 150, 200),
            "bottom_color": (30, 100, 150),
            "coral_enabled": True,
            "bubble_rate": 1.0,
            "seagrass_density": 1.0,
            "rock_density": 0.2,
        },
        "adjacent_zones": {
            "right": "shipwreck",
            "down": "deep_trench",
        }
    },
    "shipwreck": {
        "name": "沉船遗迹区",
        "description": "船只残骸遍布，水雷密集，金币宝箱丰富",
        "is_safe": False,
        "visibility_radius": 0,
        "damage_per_second": 0,
        "creature_weights": {
            "small_fish": 0.3,
            "medium_fish": 0.3,
            "piranha": 0.2,
            "turtle": 0.1,
            "wild_shark": 0.08,
            "whale": 0.02,
        },
        "powerup_weights": {
            "double_score": 0.4,
            "invincible": 0.25,
            "health": 0.2,
            "hunger": 0.1,
            "speed": 0.05,
        },
        "background": {
            "top_color": (60, 100, 140),
            "mid_color": (40, 80, 120),
            "bottom_color": (20, 60, 100),
            "coral_enabled": False,
            "wreck_enabled": True,
            "bubble_rate": 0.5,
            "seagrass_density": 0.3,
            "rock_density": 0.6,
        },
        "adjacent_zones": {
            "left": "shallow_coral",
            "down": "volcano",
        }
    },
    "deep_trench": {
        "name": "深海沟区域",
        "description": "昏暗视野，水压持续掉血，稀有大型生物出没",
        "is_safe": False,
        "visibility_radius": 200,  # 视野迷雾半径
        "damage_per_second": 2,  # 每秒掉血量
        "creature_weights": {
            "small_fish": 0.1,
            "medium_fish": 0.2,
            "piranha": 0.2,
            "turtle": 0.1,
            "whale": 0.2,
            "wild_shark": 0.2,
        },
        "powerup_weights": {
            "health": 0.35,
            "invincible": 0.25,
            "speed": 0.2,
            "hunger": 0.1,
            "double_score": 0.1,
        },
        "background": {
            "top_color": (20, 40, 60),
            "mid_color": (10, 30, 50),
            "bottom_color": (5, 15, 30),
            "coral_enabled": False,
            "bubble_rate": 0.2,
            "seagrass_density": 0.1,
            "rock_density": 0.8,
        },
        "adjacent_zones": {
            "up": "shallow_coral",
            "right": "volcano",
        }
    },
    "volcano": {
        "name": "火山熔岩区",
        "description": "高温持续扣血，特殊稀有鲨鱼刷新",
        "is_safe": False,
        "visibility_radius": 150,
        "damage_per_second": 5,  # 每秒掉血量更高
        "creature_weights": {
            "small_fish": 0.05,
            "medium_fish": 0.1,
            "piranha": 0.25,
            "wild_shark": 0.4,
            "whale": 0.1,
            "turtle": 0.1,
        },
        "powerup_weights": {
            "health": 0.4,
            "invincible": 0.3,
            "double_score": 0.15,
            "speed": 0.1,
            "hunger": 0.05,
        },
        "background": {
            "top_color": (80, 30, 20),
            "mid_color": (60, 20, 10),
            "bottom_color": (40, 10, 5),
            "coral_enabled": False,
            "lava_enabled": True,
            "bubble_rate": 1.5,
            "seagrass_density": 0.0,
            "rock_density": 0.9,
        },
        "adjacent_zones": {
            "up": "shipwreck",
            "left": "deep_trench",
        }
    }
}

# 海域地图布局（定义海域的相对位置）
ZONE_MAP = [
    ["shallow_coral", "shipwreck"],
    ["deep_trench", "volcano"],
]

# 海域切换边界
ZONE_EDGE_THRESHOLD = 50  # 距离边界多少像素时触发切换

# 鲨鱼属性常量
SHARK_BASE_HEALTH = 100
SHARK_BASE_HUNGER = 100
SHARK_BASE_SPEED = 3
SHARK_BASE_SIZE = 40
SHARK_HUNGER_DECAY = 0.05
SHARK_HUNGER_CRITICAL = 20
SHARK_HEALTH_DECAY_WHEN_HUNGRY = 0.1
SHARK_SPRINT_COST = 0.15
SHARK_SPRINT_MULTIPLIER = 1.8
SHARK_INVINCIBLE_TIME = 2000
SHARK_FLASH_INTERVAL = 100

# 升级相关常量
LEVEL_MAX = 10
EXP_BASE = 50
EXP_MULTIPLIER = 1.5
SIZE_GROWTH_PER_LEVEL = 5
SPEED_GROWTH_PER_LEVEL = 0.3
HEALTH_GROWTH_PER_LEVEL = 10

# 生物类型定义
CREATURE_TYPES = {
    "small_fish": {
        "name": "小鱼",
        "level": 1,
        "base_size": 15,
        "base_speed": 1.5,
        "health": 1,
        "damage": 0,
        "score": 10,
        "exp": 5,
        "color": YELLOW,
        "movement": "wander",
        "spawn_chance": 0.6  # 增加小鱼概率
    },
    "medium_fish": {
        "name": "中型鱼",
        "level": 2,
        "base_size": 25,
        "base_speed": 2,
        "health": 2,
        "damage": 0,
        "score": 25,
        "exp": 12,
        "color": ORANGE,
        "movement": "straight",
        "spawn_chance": 0.2
    },
    "piranha": {
        "name": "食人鱼",
        "level": 3,
        "base_size": 20,
        "base_speed": 2.5,
        "health": 3,
        "damage": 5,
        "score": 40,
        "exp": 20,
        "color": RED,
        "movement": "chase",
        "spawn_chance": 0.05
    },
    "turtle": {
        "name": "海龟",
        "level": 4,
        "base_size": 35,
        "base_speed": 1.2,
        "health": 5,
        "damage": 3,
        "score": 60,
        "exp": 30,
        "color": BROWN,
        "movement": "float",
        "spawn_chance": 0.05
    },
    "whale": {
        "name": "鲸鱼",
        "level": 8,
        "base_size": 80,
        "base_speed": 0.8,
        "health": 10,
        "damage": 15,
        "score": 150,
        "exp": 80,
        "color": GRAY,
        "movement": "straight",
        "spawn_chance": 0.03
    },
    "wild_shark": {
        "name": "野生鲨鱼",
        "level": 0,  # 将根据体型动态设置
        "base_size": 0,  # 将根据体型动态设置
        "base_speed": 0,  # 将根据体型动态设置
        "health": 0,  # 将根据体型动态设置
        "damage": 0,  # 将根据体型动态设置
        "score": 0,  # 将根据体型动态设置
        "exp": 0,  # 将根据体型动态设置
        "color": (50, 50, 80),
        "movement": "hunt",
        "spawn_chance": 0.07
    }
}

# 野生鲨鱼体型等级
WILD_SHARK_SIZES = [
    {
        "name": "迷你鲨",
        "level": 1,
        "size": 30,
        "speed": 2,
        "health": 2,
        "damage": 3,
        "score": 50,
        "exp": 25,
        "color": (80, 80, 120),
        "movement": "hunt"
    },
    {
        "name": "幼鲨",
        "level": 3,
        "size": 45,
        "speed": 2.3,
        "health": 4,
        "damage": 8,
        "score": 80,
        "exp": 40,
        "color": (60, 60, 100),
        "movement": "hunt"
    },
    {
        "name": "青年鲨",
        "level": 5,
        "size": 55,
        "speed": 2.6,
        "health": 6,
        "damage": 12,
        "score": 120,
        "exp": 60,
        "color": (50, 50, 90),
        "movement": "hunt"
    },
    {
        "name": "成年鲨",
        "level": 6,
        "size": 65,
        "speed": 2.8,
        "health": 8,
        "damage": 18,
        "score": 180,
        "exp": 90,
        "color": (40, 40, 80),
        "movement": "hunt"
    },
    {
        "name": "大型鲨",
        "level": 8,
        "size": 80,
        "speed": 3,
        "health": 10,
        "damage": 25,
        "score": 250,
        "exp": 120,
        "color": (30, 30, 70),
        "movement": "hunt"
    },
    {
        "name": "巨鲨",
        "level": 10,
        "size": 100,
        "speed": 3.2,
        "health": 15,
        "damage": 35,
        "score": 400,
        "exp": 200,
        "color": (20, 20, 60),
        "movement": "hunt"
    }
]

# 道具类型定义
POWERUP_TYPES = {
    "hunger": {
        "name": "恢复饥饿值",
        "description": "恢复50%饥饿值",
        "duration": 0,  # 即时效果
        "color": ORANGE,
        "effect": "restore_hunger"
    },
    "health": {
        "name": "恢复血量",
        "description": "恢复30%血量",
        "duration": 0,  # 即时效果
        "color": RED,
        "effect": "restore_health"
    },
    "invincible": {
        "name": "临时无敌",
        "description": "5秒内无敌",
        "duration": 5000,
        "color": PURPLE,
        "effect": "invincible"
    },
    "double_score": {
        "name": "双倍分数",
        "description": "10秒内分数翻倍",
        "duration": 10000,
        "color": GOLD,
        "effect": "double_score"
    },
    "speed": {
        "name": "临时加速",
        "description": "8秒内移动速度提升50%",
        "duration": 8000,
        "color": CYAN,
        "effect": "speed"
    }
}

# 道具生成参数
POWERUP_SPAWN_INTERVAL = 10000  # 每10秒尝试生成一次
POWERUP_SPAWN_CHANCE = 0.3  # 每次尝试的生成概率
POWERUP_SIZE = 25

# 背景相关参数
SCROLL_SPEED = 1
SEAGRASS_COUNT = 15
BUBBLE_COUNT = 10
BUBBLE_SPAWN_INTERVAL = 500

# UI相关参数
UI_FONT_SIZE = 24
UI_MARGIN = 10
BAR_WIDTH = 200
BAR_HEIGHT = 20

# 碰撞检测
COLLISION_RADIUS_MULTIPLIER = 0.8

# 野生鲨鱼攻击参数
AGGRO_DISTANCE = 200  # 野生鲨鱼开始追击的距离
ATTACK_COOLDOWN = 1000  # 攻击冷却时间

# 闪光效果
FLASH_DURATION = 300  # 吞噬闪光效果持续时间
UPGRADE_FLASH_DURATION = 500  # 升级闪光效果持续时间
SCREEN_SHAKE_INTENSITY = 5  # 屏幕震动强度
SCREEN_SHAKE_DURATION = 200  # 屏幕震动持续时间

# 生物刷新参数
BASE_SPAWN_INTERVAL = 2000  # 基础刷新间隔（毫秒）
MIN_SPAWN_INTERVAL = 500  # 最小刷新间隔
SPAWN_INTERVAL_DECREASE_PER_LEVEL = 100  # 每级减少的刷新间隔

# 高分保存
HIGH_SCORE_FILE = "highscore.txt"

# 工具函数
def calculate_angle(x1, y1, x2, y2):
    """计算两点之间的角度（弧度）"""
    return math.atan2(y2 - y1, x2 - x1)

def calculate_distance(x1, y1, x2, y2):
    """计算两点之间的距离"""
    return math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)

def clamp(value, min_value, max_value):
    """将值限制在指定范围内"""
    return max(min_value, min(max_value, value))

def lerp(a, b, t):
    """线性插值"""
    return a + (b - a) * t

def draw_shark(surface, x, y, size, angle, color):
    """
    绘制鲨鱼形状 - 改进版，前后方向更清晰
    :param surface: 绘制表面
    :param x, y: 中心坐标
    :param size: 大小
    :param angle: 旋转角度（弧度）- 0 表示朝右，pi/2 表示朝下，pi 表示朝左，-pi/2 表示朝上
    :param color: 颜色
    """
    # 关键原则：
    # 1. 先定义所有相对于鲨鱼中心的局部坐标（未旋转，朝右的形态：鼻尖在右，尾巴在左）
    # 2. 统一应用 angle 旋转
    # 不再使用 facing_right 参数，只用 angle 决定所有朝向
    
    # ==================== 步骤1：定义所有局部坐标（朝右时：鼻尖在右，尾巴在左） ====================
    
    # 鲨鱼身体的基本点（相对中心，朝右时）
    body_points_local = [
        (size * 0.85, 0),  # 鼻尖 - 更尖（右边）
        (size * 0.6, size * 0.25),  # 身体右上
        (size * 0.3, size * 0.3),   # 身体中部右上
        (-size * 0.3, size * 0.25),  # 身体右下
        (-size * 0.6, size * 0.15),  # 尾巴右
        (-size * 0.85, 0),  # 尾巴尖（左边）
        (-size * 0.6, -size * 0.15),  # 尾巴左
        (-size * 0.3, -size * 0.25),  # 身体左下
        (size * 0.3, -size * 0.3),   # 身体中部左上
        (size * 0.6, -size * 0.25),  # 身体左上
    ]
    
    # 背鳍（更靠近尾部，帮助区分前后 - 在左边）
    dorsal_fin_local = [
        (-size * 0.1, 0),
        (-size * 0.2, size * 0.45),
        (-size * 0.4, 0),
    ]
    
    # 胸鳍（更靠近头部 - 在右边）
    pectoral_fin_local = [
        (size * 0.25, 0),
        (size * 0.05, size * 0.35),
        (-size * 0.1, 0),
    ]
    
    # 头部高亮区域（局部坐标 - 在右边）
    head_highlight_local = [
        (size * 0.85, 0),
        (size * 0.6, size * 0.25),
        (size * 0.2, size * 0.2),
        (size * 0.2, -size * 0.2),
        (size * 0.6, -size * 0.25),
    ]
    
    # 眼睛位置（局部坐标 - 在右边）
    eye_local = (size * 0.5, size * 0.08)  # 稍微偏上
    
    # 嘴巴位置和形状（局部坐标 - 在右边）
    mouth_center_local = (size * 0.7, 0)
    mouth_length = size * 0.3
    mouth_open = size * 0.08
    
    # 嘴巴上颚（局部坐标，相对于嘴巴中心）
    # 朝右时，嘴巴张开向左
    mouth_upper_local = [
        (0, -mouth_open),
        (-mouth_length * 0.5, -mouth_open * 0.5),
        (-mouth_length * 0.3, 0),
    ]
    
    # 嘴巴下颚（局部坐标，相对于嘴巴中心）
    mouth_lower_local = [
        (0, mouth_open),
        (-mouth_length * 0.5, mouth_open * 0.5),
        (-mouth_length * 0.3, 0),
    ]
    
    # 牙齿位置（局部坐标，相对于嘴巴中心）
    teeth_local = []
    if size > 30:
        for i in range(3):
            # 上排牙齿，分布在嘴巴内
            tooth_local = (
                -mouth_length * 0.2 + i * size * 0.08,
                -mouth_open * 0.3
            )
            teeth_local.append(tooth_local)
    
    # ==================== 步骤2：定义旋转函数 ====================
    
    cos_a = math.cos(angle)
    sin_a = math.sin(angle)
    
    def rotate_relative(px, py):
        """将局部坐标（相对于鲨鱼中心）旋转并转换为全局坐标"""
        rx = px * cos_a - py * sin_a
        ry = px * sin_a + py * cos_a
        return (x + rx, y + ry)
    
    def rotate_relative_to_point(px, py, center_x, center_y):
        """将相对于某点的局部坐标旋转并转换为全局坐标"""
        rx = px * cos_a - py * sin_a
        ry = px * sin_a + py * cos_a
        return (center_x + rx, center_y + ry)
    
    # ==================== 步骤3：旋转所有点 ====================
    
    # 主体
    body_points = [rotate_relative(px, py) for px, py in body_points_local]
    dorsal_fin = [rotate_relative(px, py) for px, py in dorsal_fin_local]
    pectoral_fin = [rotate_relative(px, py) for px, py in pectoral_fin_local]
    head_highlight = [rotate_relative(px, py) for px, py in head_highlight_local]
    
    # 眼睛
    eye_global = rotate_relative(eye_local[0], eye_local[1])
    
    # 嘴巴中心
    mouth_center_global = rotate_relative(mouth_center_local[0], mouth_center_local[1])
    
    # 嘴巴形状（相对于嘴巴中心旋转）
    mouth_upper = [rotate_relative_to_point(px, py, mouth_center_global[0], mouth_center_global[1]) 
                   for px, py in mouth_upper_local]
    mouth_lower = [rotate_relative_to_point(px, py, mouth_center_global[0], mouth_center_global[1])
                   for px, py in mouth_lower_local]
    
    # 牙齿（相对于嘴巴中心旋转）
    teeth_global = [rotate_relative_to_point(px, py, mouth_center_global[0], mouth_center_global[1])
                     for px, py in teeth_local]
    
    # ==================== 步骤4：绘制 ====================
    
    # 头部颜色（更亮，帮助区分前后）
    head_color = (
        min(255, color[0] + 40),
        min(255, color[1] + 40),
        min(255, color[2] + 60)
    )
    
    # 尾部颜色（更暗）
    tail_color = (
        max(0, color[0] - 20),
        max(0, color[1] - 20),
        max(0, color[2] - 20)
    )
    
    # 嘴巴颜色（深色）
    mouth_color = (
        max(0, color[0] - 50),
        max(0, color[1] - 50),
        max(0, color[2] - 50)
    )
    
    # 绘制身体主体
    pygame.draw.polygon(surface, color, body_points)
    
    # 绘制头部高亮区域（明显标识头部）
    pygame.draw.polygon(surface, head_color, head_highlight)
    
    # 绘制背鳍（尾部附近，暗色）
    pygame.draw.polygon(surface, tail_color, dorsal_fin)
    
    # 绘制胸鳍（头部附近，亮色）
    pygame.draw.polygon(surface, head_color, pectoral_fin)
    
    # 绘制眼睛（大而明显）
    eye_radius = int(size * 0.12)
    pygame.draw.circle(surface, WHITE, (int(eye_global[0]), int(eye_global[1])), eye_radius)
    pygame.draw.circle(surface, BLACK, (int(eye_global[0]), int(eye_global[1])), int(size * 0.07))
    # 眼珠高光
    pupil_offset = size * 0.02
    pygame.draw.circle(surface, WHITE, 
                       (int(eye_global[0] - pupil_offset), int(eye_global[1] - pupil_offset)), 
                       int(size * 0.025))
    
    # 绘制嘴巴（深色，明显）
    pygame.draw.polygon(surface, mouth_color, mouth_upper)
    pygame.draw.polygon(surface, mouth_color, mouth_lower)
    
    # 绘制牙齿（白色，明显）
    if size > 30:
        tooth_size = int(size * 0.05)
        for tooth_x, tooth_y in teeth_global:
            pygame.draw.polygon(surface, WHITE, [
                (int(tooth_x), int(tooth_y - tooth_size)),
                (int(tooth_x - tooth_size * 0.5), int(tooth_y + tooth_size * 0.5)),
                (int(tooth_x + tooth_size * 0.5), int(tooth_y + tooth_size * 0.5)),
            ])


def draw_fish(surface, x, y, size, angle, color, facing_right=True):
    """
    绘制鱼形状
    :param surface: 绘制表面
    :param x, y: 中心坐标
    :param size: 大小
    :param angle: 旋转角度（弧度）
    :param color: 颜色
    :param facing_right: 是否面向右边
    """
    # 鱼身体
    body_points_right = [
        (size * 0.7, 0),  # 嘴
        (size * 0.3, size * 0.3),  # 上身体
        (-size * 0.3, size * 0.25),  # 下后身体
        (-size * 0.5, size * 0.1),  # 尾巴右上
        (-size * 0.6, 0),  # 尾巴尖
        (-size * 0.5, -size * 0.1),  # 尾巴左上
        (-size * 0.3, -size * 0.25),  # 上后身体
        (size * 0.3, -size * 0.3),  # 下身体
    ]
    
    # 尾鳍
    tail_fin_right = [
        (-size * 0.4, 0),
        (-size * 0.7, size * 0.2),
        (-size * 0.7, -size * 0.2),
    ]
    
    # 背鳍
    dorsal_fin_right = [
        (0, 0),
        (-size * 0.1, size * 0.2),
        (-size * 0.3, 0),
    ]
    
    if not facing_right:
        body_points_right = [(-px, py) for px, py in body_points_right]
        tail_fin_right = [(-px, py) for px, py in tail_fin_right]
        dorsal_fin_right = [(-px, py) for px, py in dorsal_fin_right]
    
    # 应用旋转
    cos_a = math.cos(angle)
    sin_a = math.sin(angle)
    
    def rotate_point(px, py):
        rx = px * cos_a - py * sin_a
        ry = px * sin_a + py * cos_a
        return (x + rx, y + ry)
    
    body_points = [rotate_point(px, py) for px, py in body_points_right]
    tail_fin = [rotate_point(px, py) for px, py in tail_fin_right]
    dorsal_fin = [rotate_point(px, py) for px, py in dorsal_fin_right]
    
    # 绘制
    pygame.draw.polygon(surface, color, body_points)
    pygame.draw.polygon(surface, tuple(max(c - 30, 0) for c in color), tail_fin)
    pygame.draw.polygon(surface, tuple(min(c + 20, 255) for c in color), dorsal_fin)
    
    # 眼睛
    eye_offset_x = size * 0.4 if facing_right else -size * 0.4
    eye_x = x + eye_offset_x * cos_a
    eye_y = y + eye_offset_x * sin_a
    pygame.draw.circle(surface, WHITE, (int(eye_x), int(eye_y)), int(size * 0.08))
    pygame.draw.circle(surface, BLACK, (int(eye_x), int(eye_y)), int(size * 0.05))


def draw_turtle(surface, x, y, size, angle, color):
    """
    绘制海龟形状
    :param surface: 绘制表面
    :param x, y: 中心坐标
    :param size: 大小
    :param angle: 旋转角度（弧度）
    :param color: 颜色
    """
    cos_a = math.cos(angle)
    sin_a = math.sin(angle)
    
    def rotate_point(px, py):
        rx = px * cos_a - py * sin_a
        ry = px * sin_a + py * cos_a
        return (x + rx, y + ry)
    
    # 龟壳（椭圆形）
    shell_rect = pygame.Rect(
        x - size * 0.6,
        y - size * 0.4,
        size * 1.2,
        size * 0.8
    )
    # 旋转矩形比较复杂，这里用多边形近似
    
    shell_points = [
        (size * 0.6, 0),
        (size * 0.4, size * 0.4),
        (-size * 0.4, size * 0.4),
        (-size * 0.6, 0),
        (-size * 0.4, -size * 0.4),
        (size * 0.4, -size * 0.4),
    ]
    shell_points = [rotate_point(px, py) for px, py in shell_points]
    pygame.draw.polygon(surface, color, shell_points)
    
    # 壳上的花纹
    shell_pattern = [
        (0, 0),
        (0, size * 0.2),
        (-size * 0.2, size * 0.1),
    ]
    for i in range(3):
        offset = (i - 1) * size * 0.3
        pattern_rotated = [rotate_point(px + offset, py) for px, py in shell_pattern]
        pygame.draw.polygon(surface, tuple(max(c - 20, 0) for c in color), pattern_rotated)
    
    # 头
    head_points = [
        (size * 0.8, 0),
        (size * 0.6, size * 0.15),
        (size * 0.5, size * 0.1),
        (size * 0.5, -size * 0.1),
        (size * 0.6, -size * 0.15),
    ]
    head_points = [rotate_point(px, py) for px, py in head_points]
    # 使用 min 确保颜色值不超过 255
    head_color = (
        min(255, color[0] + 20),
        min(255, color[1] + 20),
        min(255, color[2] + 20)
    )
    pygame.draw.polygon(surface, head_color, head_points)
    
    # 眼睛
    eye_x = x + size * 0.7 * cos_a
    eye_y = y + size * 0.7 * sin_a
    pygame.draw.circle(surface, BLACK, (int(eye_x), int(eye_y)), int(size * 0.05))
    
    # 四肢
    limbs = [
        (size * 0.3, size * 0.35),  # 前右
        (size * 0.3, -size * 0.35),  # 前左
        (-size * 0.3, size * 0.35),  # 后右
        (-size * 0.3, -size * 0.35),  # 后左
    ]
    for lx, ly in limbs:
        limb_points = [
            (lx, ly),
            (lx + size * 0.1, ly + size * 0.1),
            (lx - size * 0.05, ly + size * 0.15),
            (lx - size * 0.1, ly),
        ]
        limb_points = [rotate_point(px, py) for px, py in limb_points]
        # 使用 min 确保颜色值不超过 255
        limb_color = (
            min(255, color[0] + 10),
            min(255, color[1] + 10),
            min(255, color[2] + 10)
        )
        pygame.draw.polygon(surface, limb_color, limb_points)


def draw_whale(surface, x, y, size, angle, color, facing_right=True):
    """
    绘制鲸鱼形状
    :param surface: 绘制表面
    :param x, y: 中心坐标
    :param size: 大小
    :param angle: 旋转角度（弧度）
    :param color: 颜色
    :param facing_right: 是否面向右边
    """
    # 鲸鱼身体（流线型）
    body_points_right = [
        (size * 0.8, 0),  # 鼻尖
        (size * 0.5, size * 0.4),  # 上身体
        (0, size * 0.35),  # 中身体
        (-size * 0.4, size * 0.2),  # 后身体
        (-size * 0.6, size * 0.15),  # 尾巴右
        (-size * 0.8, 0),  # 尾巴尖
        (-size * 0.6, -size * 0.15),  # 尾巴左
        (-size * 0.4, -size * 0.2),  # 后身体
        (0, -size * 0.35),  # 中身体
        (size * 0.5, -size * 0.4),  # 下身体
    ]
    
    # 尾鳍
    tail_fin_right = [
        (-size * 0.6, 0),
        (-size * 0.9, size * 0.3),
        (-size * 0.8, 0),
        (-size * 0.9, -size * 0.3),
    ]
    
    # 胸鳍
    pectoral_fin_right = [
        (size * 0.1, 0),
        (-size * 0.1, size * 0.25),
        (-size * 0.3, size * 0.2),
        (-size * 0.2, 0),
    ]
    
    if not facing_right:
        body_points_right = [(-px, py) for px, py in body_points_right]
        tail_fin_right = [(-px, py) for px, py in tail_fin_right]
        pectoral_fin_right = [(-px, py) for px, py in pectoral_fin_right]
    
    # 应用旋转
    cos_a = math.cos(angle)
    sin_a = math.sin(angle)
    
    def rotate_point(px, py):
        rx = px * cos_a - py * sin_a
        ry = px * sin_a + py * cos_a
        return (x + rx, y + ry)
    
    body_points = [rotate_point(px, py) for px, py in body_points_right]
    tail_fin = [rotate_point(px, py) for px, py in tail_fin_right]
    pectoral_fin = [rotate_point(px, py) for px, py in pectoral_fin_right]
    
    # 绘制
    pygame.draw.polygon(surface, color, body_points)
    pygame.draw.polygon(surface, tuple(max(c - 20, 0) for c in color), tail_fin)
    pygame.draw.polygon(surface, tuple(min(c + 10, 255) for c in color), pectoral_fin)
    
    # 眼睛
    eye_offset_x = size * 0.5 if facing_right else -size * 0.5
    eye_x = x + eye_offset_x * cos_a - size * 0.1 * sin_a
    eye_y = y + eye_offset_x * sin_a + size * 0.1 * cos_a
    pygame.draw.circle(surface, (50, 50, 50), (int(eye_x), int(eye_y)), int(size * 0.06))
    
    # 喷水孔
    blowhole_x = x + (size * 0.1 if facing_right else -size * 0.1) * cos_a
    blowhole_y = y + (size * 0.1 if facing_right else -size * 0.1) * sin_a - size * 0.3 * cos_a
    pygame.draw.circle(surface, tuple(max(c - 10, 0) for c in color), (int(blowhole_x), int(blowhole_y)), int(size * 0.04))
