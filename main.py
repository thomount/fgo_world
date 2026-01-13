"""
FGO世界 - 游戏主入口
"""

import pygame
import sys
from wargame.ui import UIScreenManager, MainMenuScreen, CustomBattleScreen, BattleScreen
from wargame.utils.i18n import set_language
from wargame.utils.logger import get_logger

logger = get_logger('Main')


class FGOWorldGame:
    """游戏主类"""
    
    def __init__(self, width: int = 1280, height: int = 720):
        """
        初始化游戏
        
        Args:
            width: 窗口宽度
            height: 窗口高度
        """
        # 初始化pygame
        pygame.init()
        
        # 设置窗口
        self.screen_size = (width, height)
        self.screen = pygame.display.set_mode(self.screen_size)
        pygame.display.set_caption("FGO世界")
        
        # 时钟
        self.clock = pygame.time.Clock()
        self.fps = 60
        
        # UI管理器
        self.ui_manager = UIScreenManager(self.screen_size)
        
        # 注册所有屏幕
        self._register_screens()
        
        # 设置语言
        set_language('zh_CN')
        
        # 运行标志
        self.running = True
    
    def _register_screens(self) -> None:
        """注册所有UI屏幕"""
        self.ui_manager.register_screen('main_menu', MainMenuScreen)
        self.ui_manager.register_screen('custom_battle', CustomBattleScreen)
        self.ui_manager.register_screen('battle', BattleScreen)
    
    def run(self) -> None:
        """运行游戏主循环"""
        logger.info("=" * 60)
        logger.info("游戏启动")
        logger.info(f"屏幕尺寸: {self.screen_size[0]}x{self.screen_size[1]}")
        logger.info(f"FPS: {self.fps}")
        logger.info("=" * 60)
        
        # 切换到主菜单
        logger.info("切换到主菜单...")
        self.ui_manager.switch_to_screen('main_menu')
        logger.info("主菜单已加载")
        
        while self.running:
            time_delta = self.clock.tick(self.fps) / 1000.0
            
            # 处理事件
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                
                # 按ESC键退出
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        # 如果在主菜单，则退出游戏
                        if self.ui_manager.current_screen_name == 'main_menu':
                            self.running = False
                        # 战斗界面不处理ESC返回主菜单（由战斗界面自己处理）
                        elif self.ui_manager.current_screen_name == 'battle':
                            pass  # 交给战斗界面的输入处理器处理
                        # 其他界面返回主菜单
                        else:
                            self.ui_manager.switch_to_screen('main_menu')
                
                # 传递事件给UI管理器
                self.ui_manager.handle_event(event)
            
            # 更新
            self.ui_manager.update(time_delta)
            
            # 绘制
            self.ui_manager.draw(self.screen)
            
            # 刷新显示
            pygame.display.flip()
        
        # 退出
        self.quit()
    
    def quit(self) -> None:
        """退出游戏"""
        pygame.quit()
        sys.exit()


def main():
    """主函数"""
    try:
        logger.info("初始化游戏...")
        game = FGOWorldGame(1280, 720)
        game.run()
    except Exception as e:
        logger.error(f"游戏运行出错: {e}", exc_info=True)
        print(f"游戏运行出错: {e}")
        import traceback
        traceback.print_exc()
        input("按回车键退出...")


if __name__ == '__main__':
    main()
