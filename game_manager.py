"""
游戏管理模块
包含游戏的核心逻辑、状态管理、音效处理等
"""
import pygame
import os
from constants import (
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    FPS,
    GAME_TITLE,
    HIGH_SCORE_FILE,
    BLACK,
    SCREEN_SHAKE_INTENSITY,
    SCREEN_SHAKE_DURATION,
    FLASH_DURATION,
    UPGRADE_FLASH_DURATION,
)
from shark import PlayerShark
from creatures import CreatureManager
from powerups import PowerUpManager
from background import Background
from ui import GameUI


class GameState:
    """游戏状态枚举"""
    MAIN_MENU = 0
    PLAYING = 1
    PAUSED = 2
    GAME_OVER = 3


class SoundManager:
    """音效管理器"""
    
    def __init__(self):
        """初始化音效管理器"""
        self.sounds = {}
        self.music_playing = False
        
    def init_audio(self):
        """初始化音频系统"""
        try:
            pygame.mixer.init()
            self._create_sounds()
            self._create_music()
        except:
            # 如果音频初始化失败，继续运行但不播放声音
            print("警告：音频系统初始化失败，游戏将静音运行")
            
    def _create_sounds(self):
        """使用合成器创建音效"""
        try:
            # 创建简单的音效（使用正弦波生成）
            sample_rate = 44100
            
            # 吞噬音效（短促的高音）
            self._create_eat_sound(sample_rate)
            
            # 受伤音效（低沉的声音）
            self._create_hurt_sound(sample_rate)
            
            # 升级音效（上升的音阶）
            self._create_upgrade_sound(sample_rate)
            
            # 道具音效（清脆的声音）
            self._create_powerup_sound(sample_rate)
            
        except:
            # 忽略音效创建错误
            pass
            
    def _create_eat_sound(self, sample_rate):
        """创建吞噬音效"""
        import array
        import math
        
        duration = 0.15  # 秒
        num_samples = int(duration * sample_rate)
        
        # 生成声音数据
        buf = array.array('h', [0] * num_samples)
        
        for i in range(num_samples):
            t = i / sample_rate
            # 频率从高到低
            freq = 800 - 400 * t / duration
            # 音量衰减
            volume = 32767 * (1 - t / duration) * 0.3
            # 正弦波
            buf[i] = int(volume * math.sin(2 * math.pi * freq * t))
            
        try:
            sound = pygame.mixer.Sound(buffer=buf)
            self.sounds['eat'] = sound
        except:
            pass
            
    def _create_hurt_sound(self, sample_rate):
        """创建受伤音效"""
        import array
        import math
        
        duration = 0.2  # 秒
        num_samples = int(duration * sample_rate)
        
        buf = array.array('h', [0] * num_samples)
        
        for i in range(num_samples):
            t = i / sample_rate
            # 低频
            freq = 150
            # 音量
            volume = 32767 * 0.4
            # 添加一些失真
            buf[i] = int(volume * (math.sin(2 * math.pi * freq * t) * 0.8 + 
                                    math.sin(2 * math.pi * freq * 2 * t) * 0.2))
            
        try:
            sound = pygame.mixer.Sound(buffer=buf)
            self.sounds['hurt'] = sound
        except:
            pass
            
    def _create_upgrade_sound(self, sample_rate):
        """创建升级音效"""
        import array
        import math
        
        duration = 0.5  # 秒
        num_samples = int(duration * sample_rate)
        
        buf = array.array('h', [0] * num_samples)
        
        # 上升的音阶
        notes = [523.25, 659.25, 783.99, 1046.50]  # C5, E5, G5, C6
        note_duration = duration / len(notes)
        
        for i in range(num_samples):
            t = i / sample_rate
            note_index = min(int(t / note_duration), len(notes) - 1)
            freq = notes[note_index]
            # 每个音符的时间位置
            note_t = t - note_index * note_duration
            # 音量（每个音符开始时大，然后衰减）
            volume = 32767 * 0.3 * (1 - note_t / note_duration * 0.5)
            
            buf[i] = int(volume * math.sin(2 * math.pi * freq * t))
            
        try:
            sound = pygame.mixer.Sound(buffer=buf)
            self.sounds['upgrade'] = sound
        except:
            pass
            
    def _create_powerup_sound(self, sample_rate):
        """创建道具音效"""
        import array
        import math
        
        duration = 0.2  # 秒
        num_samples = int(duration * sample_rate)
        
        buf = array.array('h', [0] * num_samples)
        
        for i in range(num_samples):
            t = i / sample_rate
            # 高音
            freq = 1000
            volume = 32767 * 0.25
            buf[i] = int(volume * math.sin(2 * math.pi * freq * t))
            
        try:
            sound = pygame.mixer.Sound(buffer=buf)
            self.sounds['powerup'] = sound
        except:
            pass
            
    def _create_music(self):
        """创建背景音乐（简单的循环）"""
        # 由于创建复杂的背景音乐比较复杂，我们这里简化处理
        # 实际上可以播放一个简单的循环音效
        pass
        
    def play(self, sound_name):
        """
        播放音效
        :param sound_name: 音效名称
        """
        if sound_name in self.sounds:
            try:
                self.sounds[sound_name].play()
            except:
                pass
                
    def play_eat(self):
        """播放吞噬音效"""
        self.play('eat')
        
    def play_hurt(self):
        """播放受伤音效"""
        self.play('hurt')
        
    def play_upgrade(self):
        """播放升级音效"""
        self.play('upgrade')
        
    def play_powerup(self):
        """播放道具音效"""
        self.play('powerup')


class GameManager:
    """游戏管理器 - 游戏的核心控制类"""
    
    def __init__(self):
        """初始化游戏管理器"""
        # 游戏状态
        self.state = GameState.MAIN_MENU
        
        # 分数
        self.score = 0
        self.high_score = self._load_high_score()
        
        # 游戏对象
        self.player = None
        self.creature_manager = None
        self.powerup_manager = None
        self.background = None
        self.ui = None
        
        # 音效管理器
        self.sound_manager = SoundManager()
        
        # Pygame相关
        self.screen = None
        self.clock = None
        self.running = True
        
        # 时间跟踪
        self.last_time = 0
        
    def init(self):
        """初始化游戏"""
        # 初始化Pygame
        pygame.init()
        
        # 设置窗口
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(GAME_TITLE)
        
        # 时钟
        self.clock = pygame.time.Clock()
        
        # 初始化音频
        self.sound_manager.init_audio()
        
        # 初始化UI
        self.ui = GameUI()
        self.ui.init_fonts()
        
        # 初始化游戏对象
        self._init_game_objects()
        
        # 设置初始时间
        self.last_time = pygame.time.get_ticks()
        
    def _init_game_objects(self):
        """初始化游戏对象"""
        # 创建玩家（中心位置）
        self.player = PlayerShark(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        
        # 创建管理器
        self.creature_manager = CreatureManager()
        self.powerup_manager = PowerUpManager()
        
        # 创建背景
        self.background = Background()
        
    def _load_high_score(self):
        """
        加载最高分
        :return: 最高分
        """
        try:
            if os.path.exists(HIGH_SCORE_FILE):
                with open(HIGH_SCORE_FILE, 'r') as f:
                    return int(f.read())
        except:
            pass
        return 0
        
    def _save_high_score(self):
        """保存最高分"""
        try:
            with open(HIGH_SCORE_FILE, 'w') as f:
                f.write(str(int(self.high_score)))
        except:
            pass
            
    def run(self):
        """游戏主循环"""
        while self.running:
            # 计算时间增量
            current_time = pygame.time.get_ticks()
            dt = current_time - self.last_time
            self.last_time = current_time
            
            # 处理事件
            self._handle_events()
            
            # 更新游戏
            self._update(dt)
            
            # 渲染
            self._render()
            
            # 控制帧率
            self.clock.tick(FPS)
            
        # 退出
        pygame.quit()
        
    def _handle_events(self):
        """处理游戏事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                
            elif event.type == pygame.KEYDOWN:
                self._handle_key_down(event.key)
                
            elif event.type == pygame.KEYUP:
                self._handle_key_up(event.key)
                
            elif event.type == pygame.MOUSEBUTTONDOWN:
                self._handle_mouse_down(event.pos)
                
            elif event.type == pygame.MOUSEBUTTONUP:
                self._handle_mouse_up()
                
    def _handle_key_down(self, key):
        """
        处理按键按下事件
        :param key: 按键码
        """
        if self.state == GameState.MAIN_MENU:
            # 主菜单：任意键开始游戏
            self._start_game()
            
        elif self.state == GameState.PLAYING:
            # 游戏中
            if key in [pygame.K_p, pygame.K_ESCAPE]:
                self._toggle_pause()
                
        elif self.state == GameState.PAUSED:
            # 暂停中
            if key in [pygame.K_p, pygame.K_ESCAPE]:
                self._toggle_pause()
                
        elif self.state == GameState.GAME_OVER:
            # 游戏结束：任意键重新开始
            self._reset_game()
            
    def _handle_key_up(self, key):
        """
        处理按键释放事件
        :param key: 按键码
        """
        # 目前不需要处理按键释放
        pass
        
    def _handle_mouse_down(self, pos):
        """
        处理鼠标按下事件
        :param pos: 鼠标位置
        """
        if self.state == GameState.PLAYING and self.player:
            # 游戏中：设置移动目标
            self.player.set_mouse_target(pos)
            
    def _handle_mouse_up(self):
        """处理鼠标释放事件"""
        if self.state == GameState.PLAYING and self.player:
            # 清除鼠标目标（但其实我们应该让鲨鱼继续移动到目标位置）
            # 这里简化处理：点击后鲨鱼会一直移动到目标位置
            # 如果想要点击-释放就停止，可以在这里清除目标
            pass
            
    def _start_game(self):
        """开始游戏"""
        self.state = GameState.PLAYING
        self._reset_game()
        
    def _reset_game(self):
        """重置游戏状态"""
        self.score = 0
        self._init_game_objects()
        self.state = GameState.PLAYING
        
    def _toggle_pause(self):
        """切换暂停状态"""
        if self.state == GameState.PLAYING:
            self.state = GameState.PAUSED
        elif self.state == GameState.PAUSED:
            self.state = GameState.PLAYING
            
    def _game_over(self):
        """游戏结束"""
        self.state = GameState.GAME_OVER
        
        # 更新最高分
        if self.score > self.high_score:
            self.high_score = self.score
            self._save_high_score()
            
    def _update(self, dt):
        """
        更新游戏状态
        :param dt: 时间增量（毫秒）
        """
        if self.state == GameState.PLAYING:
            # 更新背景
            self.background.update(dt)
            
            # 获取按键状态
            keys = pygame.key.get_pressed()
            
            # 更新玩家
            if self.player:
                # 检查鼠标按钮状态
                mouse_buttons = pygame.mouse.get_pressed()
                if mouse_buttons[0]:  # 左键按下
                    mouse_pos = pygame.mouse.get_pos()
                    self.player.set_mouse_target(mouse_pos)
                    
                self.player.update(dt, keys)
                
                # 检查是否死亡
                if not self.player.is_alive():
                    self._game_over()
                    return
                    
                # 更新UI
                self.ui.update_from_player(self.player)
                self.ui.update_score(self.score, self.high_score)
                
            # 更新生物
            self.creature_manager.update(dt, self.player)
            
            # 更新道具
            self.powerup_manager.update(dt)
            
            # 碰撞检测
            self._check_collisions()
            
    def _check_collisions(self):
        """检查碰撞"""
        if not self.player:
            return
            
        # 检查与生物的碰撞
        eaten_creatures, damaging_creatures = self.creature_manager.check_collisions(self.player)
        
        # 处理被吃掉的生物
        for creature in eaten_creatures:
            score_gained, exp_gained = self.player.eat_creature(creature)
            
            # 应用双倍分数效果
            if self.player.double_score:
                score_gained *= 2
                
            self.score += score_gained
            
            # 检查升级
            has_leveled_up = self.player.add_exp(exp_gained)
            
            # 播放音效和特效
            self.sound_manager.play_eat()
            self.ui.trigger_flash("eat")
            
            if has_leveled_up:
                self.sound_manager.play_upgrade()
                self.ui.trigger_flash("upgrade")
                
        # 处理造成伤害的生物
        for creature in damaging_creatures:
            took_damage = self.player.take_damage(creature.damage)
            
            if took_damage:
                self.sound_manager.play_hurt()
                self.ui.trigger_flash("hurt")
                self.ui.trigger_screen_shake(SCREEN_SHAKE_INTENSITY, SCREEN_SHAKE_DURATION)
                
        # 检查与道具的碰撞
        collected_powerups = self.powerup_manager.check_collisions(self.player)
        
        for powerup in collected_powerups:
            # 应用道具效果
            self.player.use_powerup(powerup.effect, powerup.duration)
            self.sound_manager.play_powerup()
            
    def _render(self):
        """渲染游戏画面"""
        # 清屏
        self.screen.fill(BLACK)
        
        if self.state == GameState.MAIN_MENU:
            # 绘制主菜单
            self._draw_main_menu()
            
        elif self.state in [GameState.PLAYING, GameState.PAUSED]:
            # 绘制游戏画面
            self._draw_game()
            
            if self.state == GameState.PAUSED:
                # 绘制暂停菜单
                self.ui.draw_pause_menu(self.screen)
                
        elif self.state == GameState.GAME_OVER:
            # 绘制游戏结束
            self._draw_game_over()
            
        # 刷新显示
        pygame.display.flip()
        
    def _draw_main_menu(self):
        """绘制主菜单"""
        # 先绘制一些背景效果（游动的鱼等）
        self.background.draw(self.screen)
        
        # 绘制主菜单UI
        self.ui.draw_main_menu(self.screen, self.high_score)
        
    def _draw_game(self):
        """绘制游戏画面"""
        # 绘制背景
        self.background.draw(self.screen)
        
        # 绘制道具
        self.powerup_manager.draw(self.screen)
        
        # 绘制生物
        self.creature_manager.draw(self.screen)
        
        # 绘制玩家
        if self.player:
            self.player.draw(self.screen)
            
        # 绘制UI
        current_time = pygame.time.get_ticks()
        dt = current_time - self.last_time
        self.ui.draw_game_ui(self.screen, dt)
        
    def _draw_game_over(self):
        """绘制游戏结束画面"""
        # 先绘制游戏画面作为背景
        self._draw_game()
        
        # 检查是否是新纪录
        is_new_high_score = self.score >= self.high_score and self.score > 0
        
        # 绘制游戏结束UI
        self.ui.draw_game_over(self.screen, self.score, self.high_score, is_new_high_score)
