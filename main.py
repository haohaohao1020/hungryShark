"""
饥饿鲨鱼游戏 - 主入口文件

游戏玩法：
- 玩家控制鲨鱼在海里移动，吃比自己小的生物升级、涨分数
- 鲨鱼有饥饿值，会一直下降，饿到一定程度会掉血
- 等级越高，鲨鱼越大、速度越快，能吃的生物越多
- 同时要躲避比自己大的生物，被撞到会扣血

操作说明：
- 方向键 / WASD: 移动
- 鼠标点击: 移动到目标位置
- 空格键: 冲刺（消耗饥饿值）
- P / ESC: 暂停游戏

作者：AI Assistant
"""
import pygame
import sys
import os

# 添加当前目录到Python路径，确保可以导入模块
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from game_manager import GameManager


def main():
    """游戏主函数"""
    # 创建游戏管理器
    game = GameManager()
    
    try:
        # 初始化游戏
        game.init()
        
        # 运行游戏
        game.run()
        
    except Exception as e:
        print(f"游戏运行出错: {e}")
        import traceback
        traceback.print_exc()
        
        # 尝试退出Pygame
        try:
            pygame.quit()
        except:
            pass
        
        # 退出程序
        sys.exit(1)


if __name__ == "__main__":
    main()
