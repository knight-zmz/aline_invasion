import sys
import pygame
from time import sleep

from settings import Settings
from ship import Ship
from bullet import Bullet
from alien import Alien
from game_stats import GameStats
from button import Button

class AlienInvasion:
    """管理游戏资源和行为的类"""
    def __init__(self):
        """初始化游戏并创建游戏资源"""
        pygame.init()
        self.clock = pygame.time.Clock()
        self.settings = Settings()
        self.screen = pygame.display.set_mode(
            (self.settings.screen_width, self.settings.screen_height))
       
        pygame.display.set_caption("Alien Invasion")
        self.stats = GameStats(self)  # 创建游戏统计信息实例
        self.ship = Ship(self)
        self.bullets = pygame.sprite.Group()
        self.aliens = pygame.sprite.Group()

        # 创建一个外星人实例
        self._create_fleet()

        # 让游戏处于非活动状态
        self.game_active = False

        # 创建Play按钮
        self.play_button = Button(self, "Play")



    def run_game(self):
        """开始游戏的主循环"""
        while True:
            self._check_events()
            if self.game_active:  # 如果游戏处于活跃状态
                self.ship.update()
                self._update_bullets()
                self._update_aliens()
            self._update_screen()
            self.clock.tick(240)# 60帧每秒

            
    def _check_events(self):
        """响应按键和鼠标事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                self._check_play_button(mouse_pos)  # 检查Play按钮是否被点击
            elif event.type == pygame.KEYDOWN:# 按下键盘
                self._check_keydown_events(event)

            elif event.type == pygame.KEYUP:# 松开键盘
                self._check_keyup_events(event)
            
    def _update_screen(self):
        """更新屏幕上的图像，并切换到新屏幕"""
        self.screen.fill(self.settings.bg_color)# 填充背景色
        for bullet in self.bullets.sprites():
            bullet.draw_bullet()
        self.ship.blitme()# 绘制飞船
        self.aliens.draw(self.screen)  # 绘制外星人
        # 如果游戏处于非活动状态，就绘制Play按钮
        if not self.game_active:
            self.play_button.draw_button()
        pygame.display.flip()# 刷新屏幕

    def _update_bullets(self):
        """更新子弹的位置并删除已消失的子弹"""
        self.bullets.update()
        # 删除已消失的子弹
        for bullet in self.bullets.copy():
            if bullet.rect.bottom <= 0:
                self.bullets.remove(bullet)
        self._check_bullet_alien_collisions()

    def _check_bullet_alien_collisions(self):
        """响应子弹和外星人之间的碰撞"""
        # 检查子弹是否击中了外星人
        collisions = pygame.sprite.groupcollide(self.bullets, self.aliens, True, True)
        if not self.aliens:  # 如果外星人被全部消灭
            self.bullets.empty()    
            self._create_fleet()  # 重新创建外星人舰队

    def _check_play_button(self, mouse_pos):
        """在玩家单击Play按钮时开始新游戏"""
        if self.play_button.rect.collidepoint(mouse_pos) and not self.game_active:
            # 重置游戏统计信息
            self.stats.reset_stats()
            self.game_active = True
            # 清空外星人和子弹
            self.aliens.empty()
            self.bullets.empty()
            # 创建一艘新的飞船
            self.ship.center_ship()     
            # 创建新的外星人舰队
            self._create_fleet()

    def _update_aliens(self):
        """检查是否有外星人位于屏幕边缘，并更新外星人的位置"""
        self._check_fleet_edges()
        self.aliens.update() 
        # 检查外星人是否与飞船发生碰撞
        if pygame.sprite.spritecollideany(self.ship, self.aliens): # type: ignore
            self._ship_hit()

        # 检查是否有外星人到达屏幕底部
        self._check_aliens_bottom()

    def _ship_hit(self):
        """响应飞船被外星人撞到的情况"""
        # 如果飞船还剩余未使用的生命，就将ship_left减1
        if self.stats.ships_left > 0:
            self.stats.ships_left -= 1
            # 清空外星人和子弹
            self.aliens.empty()
            self.bullets.empty()
            # 创建一艘新的飞船
            self.ship = Ship(self)
            # 创建新的外星人舰队
            self._create_fleet()
            # 暂停一会儿
            sleep(0.5)
        else:
            self.game_active = False

    def _check_fleet_edges(self):
        """在有外星人到达屏幕边缘时采取相应措施"""
        for alien in self.aliens.sprites():
            if alien.check_edges():
                self._change_fleet_direction()
                break

    def _change_fleet_direction(self):
        """将外星人舰队下移，并改变它们的方向"""
        for alien in self.aliens.sprites():
            alien.rect.y += self.settings.fleet_drop_speed
        self.settings.fleet_direction *= -1  # 改变方向      

    def _check_keydown_events(self, event):
        """响应按下的键"""
        if event.key == pygame.K_RIGHT:
            self.ship.moving_right = True
        elif event.key == pygame.K_LEFT:
            self.ship.moving_left = True
        elif event.key == pygame.K_SPACE:
            self._fire_bullet()
        elif event.key == pygame.K_q:
            sys.exit()

    def _check_keyup_events(self, event):
        """响应松开的键"""
        if event.key == pygame.K_RIGHT:
            self.ship.moving_right = False
        elif event.key == pygame.K_LEFT:
            self.ship.moving_left = False

    def _check_aliens_bottom(self):
        """检查是否有外星人到达屏幕底部"""
        for alien in self.aliens.sprites():
            if alien.rect.bottom >= self.settings.screen_height:
                # 如果有外星人到达屏幕底部，就调用_ship_hit()
                self._ship_hit()
                break

    def _fire_bullet(self):
        """创建一颗子弹并将其加入编组"""
        if len(self.bullets) < self.settings.bullets_allowed:
            new_bullet = Bullet(self)
            self.bullets.add(new_bullet)

    def _create_fleet(self):
        """创建一个外星舰队"""
        #创建一个外星人,再不断添加，直到填满屏幕
        #外星人的间距为外星人图像的宽度和外星人图像的高度
        alien = Alien(self)
        alien_width, alien_height = alien.rect.size

        current_x, current_y = alien_width, alien_height
        while current_y < self.settings.screen_height - 3 * alien_height:
            while current_x < self.settings.screen_width - 2*alien_width:
                self._create_alien(current_x,current_y)
                current_x += 2 * alien_width

            #添加一行外星人后，重置x值并递增y值
            current_x = alien_width
            current_y += 2 * alien_height

    def _create_alien(self, x_position, y_position):
        """在指定位置创建一个外星人"""
        new_alien = Alien(self)
        new_alien.x = x_position # 设置外星人的准确水平位置???
        # 设置外星人的rect位置
        new_alien.rect.x = x_position 
        new_alien.rect.y = y_position

        self.aliens.add(new_alien)

    
if __name__ == '__main__':
    # 创建游戏实例并运行游戏
    ai = AlienInvasion()
    ai.run_game()