#! /usr/bin/env python
# -*- coding: utf-8 -*-

import sys
import random
from pygame.locals import *

from config.settings import *
from src.plane import OurPlane  # 导入我们的飞机
from src.enemy import SmallEnemy, MidEnemy, BigEnemy
from src.bullet import Bullet
from src.weapon import *
from src.powerup import *
from src.particles import ParticleSystem
from src.game_manager import GameManager

# 游戏状态枚举
class GameState:
    MENU = "menu"      # 主菜单状态
    PLAYING = "playing"  # 游戏进行中
    PAUSED = "paused"    # 游戏暂停
    GAME_OVER = "game_over"  # 游戏结束


# 按钮类
class Button:
    def __init__(self, x, y, width, height, text, font, color=(70, 130, 180), hover_color=(100, 149, 237)):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.font = font
        self.color = color
        self.hover_color = hover_color
        self.is_hovered = False
        self.click_animation = 0
        
    def draw(self, screen):
        # 计算按钮颜色和位置（点击动画效果）
        current_rect = self.rect.copy()
        if self.click_animation > 0:
            current_rect.inflate_ip(-4, -4)
            self.click_animation -= 1
            
        # 绘制按钮阴影
        shadow_rect = current_rect.copy()
        shadow_rect.move_ip(3, 3)
        pygame.draw.rect(screen, (30, 30, 30, 100), shadow_rect, border_radius=10)
        
        # 绘制按钮背景（渐变效果）
        color = self.hover_color if self.is_hovered else self.color
        pygame.draw.rect(screen, color, current_rect, border_radius=10)
        
        # 绘制按钮边框
        border_color = (255, 215, 0) if self.is_hovered else (255, 255, 255)
        pygame.draw.rect(screen, border_color, current_rect, 3, border_radius=10)
        
        # 绘制按钮文字
        text_color = (255, 255, 255) if not self.is_hovered else (255, 255, 0)
        text_surface = self.font.render(self.text, True, text_color)
        text_rect = text_surface.get_rect(center=current_rect.center)
        screen.blit(text_surface, text_rect)
        
    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.is_hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                self.click_animation = 5  # 点击动画帧数
                return True
        return False


bg_size = 480, 852  # 初始化游戏背景大小(宽, 高)
screen = pygame.display.set_mode(bg_size)  # 设置背景对话框
pygame.display.set_caption("飞机大战")  # 设置标题

background = pygame.image.load(os.path.join(BASE_DIR, "material/image/background.png"))  # 加载背景图片,并设置为不透明

# 初始化字体
pygame.font.init()

def load_chinese_font(size):
    """加载支持中文的字体"""
    # 尝试使用pygame的SysFont获取系统中文字体
    chinese_fonts = [
        "SimHei",      # 黑体
        "Microsoft YaHei",  # 微软雅黑
        "SimSun",      # 宋体
        "KaiTi",       # 楷体
        "FangSong",    # 仿宋
        "STZhongsong", # 华文中宋
        "STKaiti",     # 华文楷体
        "Arial Unicode MS",  # Arial Unicode
    ]
    
    for font_name in chinese_fonts:
        try:
            font = pygame.font.SysFont(font_name, size)
            # 测试字体是否能正确渲染中文
            test_surface = font.render("测试", True, (255, 255, 255))
            if test_surface.get_width() > 0:
                return font
        except:
            continue
    
    # 如果都不可用，尝试直接使用字体文件路径
    font_paths = [
        "C:/Windows/Fonts/simhei.ttf",      # 黑体
        "C:/Windows/Fonts/msyh.ttc",        # 微软雅黑
        "C:/Windows/Fonts/simsun.ttc",      # 宋体
        "C:/Windows/Fonts/simkai.ttf",      # 楷体
        "C:/Windows/Fonts/simfang.ttf",     # 仿宋
    ]
    
    for font_path in font_paths:
        try:
            return pygame.font.Font(font_path, size)
        except:
            continue
    
    # 如果所有字体都不可用，使用pygame默认字体
    return pygame.font.Font(None, size)

# 创建支持中文的字体
font_large = load_chinese_font(48)
font_medium = load_chinese_font(20)
font_small = load_chinese_font(24)

# 创建按钮（根据字体调整尺寸并居中）
button_w, button_h = 140, 50
button_x = (bg_size[0] - button_w) // 2
start_button = Button(button_x, 300, button_w, button_h, "开始游戏", font_medium)
pause_button = Button(button_x, 370, button_w, button_h, "暂停", font_medium)
resume_button = Button(button_x, 370, button_w, button_h, "继续", font_medium)
stop_button = Button(button_x, 440, button_w, button_h, "停止游戏", font_medium)
restart_button = Button(button_x, 370, button_w, button_h, "重新开始", font_medium)


# 血槽颜色绘制
color_black = (0, 0, 0)
color_green = (0, 255, 0)
color_red = (255, 0, 0)
color_white = (255, 255, 255)

# 获取我方飞机
our_plane = OurPlane(bg_size)

# 游戏状态
game_state = GameState.MENU
clock = pygame.time.Clock()

# 游戏管理器
game_manager = GameManager()
new_record = False

# 粒子系统
particle_system = ParticleSystem()

# 武器系统
weapon_system = {
    "basic": BasicWeapon(),
    "double": DoubleWeapon(),
    "laser": LaserWeapon(),
    "missile": MissileWeapon(),
    "spread": SpreadWeapon()
}


def add_small_enemies(group1, group2, num):
    """
    添加小型敌机
    指定个敌机对象添加到精灵组（sprite.group）
    参数group1、group2是两个精灵组类型的形参，用以存储多个精灵对象（敌机）。
    需要注意的一点是group既然是特定的精灵组结构体，在向其内部添加精灵对象时需要调用其对应的成员函数add()
    """
    for i in range(num):
        small_enemy = SmallEnemy(bg_size)
        group1.add(small_enemy)
        group2.add(small_enemy)


def reset_game():
    """重置游戏状态"""
    global our_plane, enemies, small_enemies, mid_enemies, big_enemies, powerups, bullet_index, e1_destroy_index, e2_destroy_index, e3_destroy_index, me_destroy_index, new_record, bullet1
    our_plane = OurPlane(bg_size)
    enemies = pygame.sprite.Group()
    small_enemies = pygame.sprite.Group()
    mid_enemies = pygame.sprite.Group()
    big_enemies = pygame.sprite.Group()
    powerups = pygame.sprite.Group()
    add_small_enemies(small_enemies, enemies, 6)
    
    # 重新初始化子弹
    bullet1 = []
    bullet_num = 6
    for i in range(bullet_num):
        bullet1.append(Bullet(our_plane.rect.midtop))
    
    bullet_index = 0
    e1_destroy_index = 0
    e2_destroy_index = 0
    e3_destroy_index = 0
    me_destroy_index = 0
    game_manager.start_game()
    particle_system.clear()
    new_record = False


def draw_menu():
    """绘制主菜单"""
    screen.blit(background, (0, 0))
    
    # 绘制半透明背景层
    overlay = pygame.Surface(bg_size, pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 100))
    screen.blit(overlay, (0, 0))
    
    # 绘制标题 - 添加阴影效果
    shadow_text = font_large.render("飞机大战", True, (50, 50, 50))
    shadow_rect = shadow_text.get_rect(center=(bg_size[0]//2 + 3, 150 + 3))
    screen.blit(shadow_text, shadow_rect)
    
    title_text = font_large.render("飞机大战", True, (255, 215, 0))  # 金色标题
    title_rect = title_text.get_rect(center=(bg_size[0]//2, 150))
    screen.blit(title_text, title_rect)
    
    # 绘制副标题
    subtitle_text = font_medium.render("PLANE BATTLE", True, (200, 200, 255))
    subtitle_rect = subtitle_text.get_rect(center=(bg_size[0]//2, 190))
    screen.blit(subtitle_text, subtitle_rect)
    
    # 绘制装饰线
    pygame.draw.line(screen, (255, 215, 0), (bg_size[0]//2 - 100, 220), (bg_size[0]//2 + 100, 220), 3)
    
    # 绘制按钮
    start_button.draw(screen)
    
    # 绘制操作说明 - 多行显示
    instructions = [
        "操作说明:",
        "WASD/方向键 - 移动",
        "空格键 - 暂停/开始",
        "B键 - 使用炸弹",
        "ESC键 - 返回菜单"
    ]
    
    y_start = 520
    for i, instruction in enumerate(instructions):
        color = (255, 255, 0) if i == 0 else (200, 200, 200)
        font = font_medium if i == 0 else font_small
        instruction_text = font.render(instruction, True, color)
        instruction_rect = instruction_text.get_rect(center=(bg_size[0]//2, y_start + i * 25))
        screen.blit(instruction_text, instruction_rect)


def draw_pause_overlay():
    """绘制暂停覆盖层"""
    # 创建半透明覆盖层
    overlay = pygame.Surface(bg_size, pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 160))
    screen.blit(overlay, (0, 0))
    
    # 绘制暂停面板
    pause_panel = pygame.Surface((320, 280), pygame.SRCALPHA)
    pause_panel.fill((20, 20, 40, 200))
    panel_x = (bg_size[0] - 320) // 2
    panel_y = (bg_size[1] - 280) // 2
    screen.blit(pause_panel, (panel_x, panel_y))
    
    # 绘制面板边框
    pygame.draw.rect(screen, (100, 149, 237), (panel_x, panel_y, 320, 280), 3, border_radius=15)
    
    # 绘制暂停图标和文字
    pause_text = font_large.render("⏸ 游戏暂停", True, (255, 215, 0))
    pause_rect = pause_text.get_rect(center=(bg_size[0]//2, panel_y + 50))
    screen.blit(pause_text, pause_rect)
    
    # 绘制装饰线
    pygame.draw.line(screen, (255, 215, 0), (panel_x + 40, panel_y + 80), (panel_x + 280, panel_y + 80), 2)
    
    # 绘制当前游戏统计
    stats_y = panel_y + 100
    stats = [
        ("分数", f"{game_manager.score:,}", (255, 255, 255)),
        ("关卡", f"Lv.{game_manager.level}", (144, 238, 144)),
        ("连击", f"x{game_manager.combo}", (255, 165, 0)),
        ("生命", f"{our_plane.health}/{our_plane.max_health}", (255, 69, 0)),
        ("炸弹", f"{our_plane.bombs}", (255, 140, 0))
    ]
    
    for i, (label, value, color) in enumerate(stats):
        label_text = font_small.render(f"{label}:", True, (200, 200, 200))
        value_text = font_medium.render(value, True, color)
        
        screen.blit(label_text, (panel_x + 40, stats_y + i * 25))
        screen.blit(value_text, (panel_x + 120, stats_y + i * 25))

    # 绘制按钮
    resume_button.draw(screen)
    stop_button.draw(screen)
    
    # 绘制操作说明
    instructions = ["空格键 - 继续游戏", "ESC键 - 返回菜单"]
    for i, instruction in enumerate(instructions):
        instruction_text = font_small.render(instruction, True, (180, 180, 180))
        instruction_rect = instruction_text.get_rect(center=(bg_size[0]//2, panel_y + 240 + i * 20))
        screen.blit(instruction_text, instruction_rect)


def draw_game_over():
    """绘制游戏结束界面"""
    screen.blit(background, (0, 0))
    
    # 绘制半透明覆盖层
    overlay = pygame.Surface(bg_size, pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 150))
    screen.blit(overlay, (0, 0))
    
    # 绘制游戏结束文字 - 添加动画效果
    shadow_text = font_large.render("游戏结束", True, (100, 0, 0))
    shadow_rect = shadow_text.get_rect(center=(bg_size[0]//2 + 2, 150 + 2))
    screen.blit(shadow_text, shadow_rect)
    
    game_over_text = font_large.render("游戏结束", True, (255, 69, 0))
    game_over_rect = game_over_text.get_rect(center=(bg_size[0]//2, 150))
    screen.blit(game_over_text, game_over_rect)
    
    # 绘制装饰线
    pygame.draw.line(screen, (255, 69, 0), (bg_size[0]//2 - 120, 180), (bg_size[0]//2 + 120, 180), 3)
    
    # 绘制分数面板
    score_panel = pygame.Surface((300, 80), pygame.SRCALPHA)
    score_panel.fill((0, 0, 0, 180))
    screen.blit(score_panel, (bg_size[0]//2 - 150, 200))
    pygame.draw.rect(screen, (255, 215, 0), (bg_size[0]//2 - 150, 200, 300, 80), 2, border_radius=10)
    
    # 分数显示
    score_label = font_medium.render("最终分数", True, (255, 215, 0))
    score_label_rect = score_label.get_rect(center=(bg_size[0]//2, 220))
    screen.blit(score_label, score_label_rect)
    
    score_value = font_large.render(f"{game_manager.score:,}", True, (255, 255, 255))
    score_value_rect = score_value.get_rect(center=(bg_size[0]//2, 250))
    screen.blit(score_value, score_value_rect)
    
    # 新纪录闪烁效果
    if new_record:
        import time
        if int(time.time() * 3) % 2:  # 闪烁效果
            record_text = font_medium.render("★ 新纪录! ★", True, (255, 255, 0))
            record_rect = record_text.get_rect(center=(bg_size[0]//2, 290))
            screen.blit(record_text, record_rect)

    # 绘制高分榜面板
    try:
        top_scores = game_manager.high_scores[:5]
        if top_scores:
            leaderboard_panel = pygame.Surface((350, 140), pygame.SRCALPHA)
            leaderboard_panel.fill((0, 0, 0, 160))
            screen.blit(leaderboard_panel, (bg_size[0]//2 - 175, 320))
            pygame.draw.rect(screen, (100, 149, 237), (bg_size[0]//2 - 175, 320, 350, 140), 2, border_radius=8)
            
            title_text = font_medium.render("🏆 排行榜 🏆", True, (255, 215, 0))
            title_rect = title_text.get_rect(center=(bg_size[0]//2, 340))
            screen.blit(title_text, title_rect)
            
            y = 365
            for idx, entry in enumerate(top_scores, 1):
                # 排名颜色
                rank_colors = [(255, 215, 0), (192, 192, 192), (205, 127, 50), (255, 255, 255), (255, 255, 255)]
                color = rank_colors[idx-1] if idx <= len(rank_colors) else (255, 255, 255)
                
                line = f"{idx}. {entry['score']:,} 分  Lv{entry.get('level', 1)}  连击{entry.get('max_combo', 0)}"
                line_text = font_small.render(line, True, color)
                line_rect = line_text.get_rect(center=(bg_size[0]//2, y))
                screen.blit(line_text, line_rect)
                y += 20
    except Exception:
        pass

    # 绘制按钮
    restart_button.draw(screen)
    stop_button.draw(screen)
    
    # 绘制操作说明
    instructions = ["R键 - 重新开始", "ESC键 - 返回菜单"]
    for i, instruction in enumerate(instructions):
        instruction_text = font_small.render(instruction, True, (200, 200, 200))
        instruction_rect = instruction_text.get_rect(center=(bg_size[0]//2, 520 + i * 25))
        screen.blit(instruction_text, instruction_rect)


def main():
    global game_state, our_plane, enemies, small_enemies, mid_enemies, big_enemies, powerups, bullet_index, e1_destroy_index, e2_destroy_index, e3_destroy_index, me_destroy_index
    
    # 响应音乐
    pygame.mixer.music.play(-1)  # loops 接收该参数, -1 表示无限循环(默认循环播放一次)
    running = True
    switch_image = False  # 切换飞机的标识位(使飞机具有喷气式效果)
    delay = 60  # 对一些效果进行延迟, 效果更好一些

    enemies = pygame.sprite.Group()  # 生成敌方飞机组(一种精灵组用以存储所有敌机精灵)
    small_enemies = pygame.sprite.Group()  # 敌方小型飞机组(不同型号敌机创建不同的精灵组来存储)
    mid_enemies = pygame.sprite.Group()  # 中型敌机组
    big_enemies = pygame.sprite.Group()  # 大型敌机（BOSS）组
    powerups = pygame.sprite.Group()  # 道具组

    add_small_enemies(small_enemies, enemies, 6)  # 生成若干敌方小型飞机

    # 定义子弹, 各种敌机和我方敌机的毁坏图像索引
    bullet_index = 0
    e1_destroy_index = 0
    e2_destroy_index = 0
    e3_destroy_index = 0
    me_destroy_index = 0

    # 定义子弹实例化个数
    bullet1 = []
    bullet_num = 6
    for i in range(bullet_num):
        bullet1.append(Bullet(our_plane.rect.midtop))

    while running:
        # 设置帧数
        clock.tick(60)

        # 处理事件
        for event in pygame.event.get():
            if event.type == pygame.QUIT:  # 如果用户按下屏幕上的关闭按钮，触发QUIT事件，程序退出
                pygame.quit()
                sys.exit()
            
            # 处理按钮点击事件
            if game_state == GameState.MENU:
                if start_button.handle_event(event):
                    game_state = GameState.PLAYING
                    button_down_sound.play()
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    game_state = GameState.PLAYING
                    button_down_sound.play()
                    
            elif game_state == GameState.PAUSED:
                if resume_button.handle_event(event):
                    game_state = GameState.PLAYING
                    button_down_sound.play()
                elif stop_button.handle_event(event):
                    game_state = GameState.MENU
                    reset_game()
                    button_down_sound.play()
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    game_state = GameState.PLAYING
                    button_down_sound.play()
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    game_state = GameState.MENU
                    reset_game()
                    button_down_sound.play()
                    
            elif game_state == GameState.GAME_OVER:
                if restart_button.handle_event(event):
                    game_state = GameState.PLAYING
                    reset_game()
                    button_down_sound.play()
                elif stop_button.handle_event(event):
                    game_state = GameState.MENU
                    reset_game()
                    button_down_sound.play()
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                    game_state = GameState.PLAYING
                    reset_game()
                    button_down_sound.play()
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    game_state = GameState.MENU
                    reset_game()
                    button_down_sound.play()
                    
            elif game_state == GameState.PLAYING:
                if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    game_state = GameState.PAUSED
                    button_down_sound.play()
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    game_state = GameState.MENU
                    reset_game()
                    button_down_sound.play()
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_b:
                    # 使用炸弹
                    if our_plane.use_bomb():
                        bomb_sound.play()
                        # 清除所有敌机
                        for enemy in enemies:
                            enemy.active = False
                            particle_system.add_explosion(enemy.rect.centerx, enemy.rect.centery, 10)
                        # 清除所有道具
                        for powerup in powerups:
                            powerup.active = False

        # 根据游戏状态绘制不同的界面
        if game_state == GameState.MENU:
            draw_menu()
        elif game_state == GameState.PLAYING:
            # 更新游戏管理器
            game_manager.update_combo()
            level_up = game_manager.get_level()
            
            # 更新飞机效果
            our_plane.update_effects()
            
            # 更新粒子系统
            particle_system.update()
            
            # 生成敌机
            if game_manager.should_spawn_enemy():
                if random.randint(1, 10) <= 7:  # 70%概率生成小敌机
                    small_enemy = SmallEnemy(bg_size)
                    small_enemies.add(small_enemy)
                    enemies.add(small_enemy)
                elif random.randint(1, 10) <= 9:  # 20%概率生成中型敌机
                    mid_enemy = MidEnemy(bg_size)
                    mid_enemies.add(mid_enemy)
                    enemies.add(mid_enemy)
                    
            # 生成BOSS
            if game_manager.should_spawn_boss():
                big_enemy = BigEnemy(bg_size)
                big_enemies.add(big_enemy)
                enemies.add(big_enemy)
                
            # 生成道具
            if game_manager.should_spawn_powerup():
                powerup = create_random_powerup(bg_size)
                powerups.add(powerup)
            
            # 绘制游戏画面
            screen.blit(background, (0, 0))

            # 绘制我方飞机的两种不同的形式
            if not delay % 3:
                switch_image = not switch_image

            # 绘制小型敌机
            for each in small_enemies:
                if each.active:
                    each.move()
                    screen.blit(each.image, each.rect)
                    # 绘制现代化血条
                    bar_width = each.rect.width
                    bar_height = 4
                    bar_x = each.rect.left
                    bar_y = each.rect.top - 8
                    
                    # 血条背景
                    bg_rect = pygame.Rect(bar_x, bar_y, bar_width, bar_height)
                    pygame.draw.rect(screen, (50, 50, 50), bg_rect, border_radius=2)
                    pygame.draw.rect(screen, (200, 200, 200), bg_rect, 1, border_radius=2)
                    
                    # 血条填充
                    energy_remain = each.energy / SmallEnemy.energy
                    if energy_remain > 0.6:
                        energy_color = (0, 255, 0)  # 绿色
                    elif energy_remain > 0.3:
                        energy_color = (255, 255, 0)  # 黄色
                    else:
                        energy_color = (255, 0, 0)  # 红色
                    
                    fill_width = int(bar_width * energy_remain)
                    if fill_width > 0:
                        fill_rect = pygame.Rect(bar_x, bar_y, fill_width, bar_height)
                        pygame.draw.rect(screen, energy_color, fill_rect, border_radius=2)
                else:
                    # 敌机首次进入爆炸动画时结算分数
                    if e1_destroy_index == 0:
                        enemy1_down_sound.play()
                        game_manager.add_score(100)
                        particle_system.add_explosion(each.rect.centerx, each.rect.centery, 8)
                    screen.blit(each.destroy_images[e1_destroy_index], each.rect)
                    e1_destroy_index = (e1_destroy_index + 1) % 4
                    if e1_destroy_index == 0:
                        each.reset()
                        
            # 绘制中型敌机
            for each in mid_enemies:
                if each.active:
                    each.move()
                    # 检查是否被击中
                    if each.hit and pygame.time.get_ticks() - each.hit_time < 200:
                        screen.blit(each.hit_image, each.rect)
                    else:
                        screen.blit(each.image, each.rect)
                    # 绘制中型敌机血条（更厚）
                    bar_width = each.rect.width
                    bar_height = 6
                    bar_x = each.rect.left
                    bar_y = each.rect.top - 10
                    
                    # 血条背景
                    bg_rect = pygame.Rect(bar_x, bar_y, bar_width, bar_height)
                    pygame.draw.rect(screen, (40, 40, 40), bg_rect, border_radius=3)
                    pygame.draw.rect(screen, (255, 255, 255), bg_rect, 1, border_radius=3)
                    
                    # 血条填充
                    energy_remain = each.energy / each.max_energy
                    if energy_remain > 0.6:
                        energy_color = (0, 255, 0)
                    elif energy_remain > 0.3:
                        energy_color = (255, 165, 0)
                    else:
                        energy_color = (255, 0, 0)
                    
                    fill_width = int(bar_width * energy_remain)
                    if fill_width > 0:
                        fill_rect = pygame.Rect(bar_x, bar_y, fill_width, bar_height)
                        pygame.draw.rect(screen, energy_color, fill_rect, border_radius=3)
                        
                        # 添加光泽效果
                        gloss_rect = pygame.Rect(bar_x, bar_y, fill_width, bar_height // 2)
                        gloss_color = tuple(min(255, c + 50) for c in energy_color)
                        pygame.draw.rect(screen, gloss_color, gloss_rect, border_radius=3)
                else:
                    # 中型机进入爆炸动画第一帧时结算分数（防重复）
                    if e2_destroy_index == 0 and not getattr(each, 'counted', False):
                        each.counted = True
                        enemy2_down_sound.play()
                        game_manager.add_score(500)
                        particle_system.add_explosion(each.rect.centerx, each.rect.centery, 15)
                    screen.blit(each.destroy_images[e2_destroy_index], each.rect)
                    e2_destroy_index = (e2_destroy_index + 1) % 4
                    if e2_destroy_index == 0:
                        each.reset()
                        
            # 绘制大型敌机（BOSS）
            for each in big_enemies:
                if each.active:
                    each.move()
                    each.update_image()
                    # 检查是否被击中
                    if each.hit and pygame.time.get_ticks() - each.hit_time < 200:
                        screen.blit(each.hit_image, each.rect)
                    else:
                        screen.blit(each.image, each.rect)
                    # 绘制BOSS血条（特殊样式）
                    bar_width = each.rect.width + 20
                    bar_height = 8
                    bar_x = each.rect.left - 10
                    bar_y = each.rect.top - 15
                    
                    # BOSS血条背景（带阴影）
                    shadow_rect = pygame.Rect(bar_x + 2, bar_y + 2, bar_width, bar_height)
                    pygame.draw.rect(screen, (20, 20, 20), shadow_rect, border_radius=4)
                    
                    bg_rect = pygame.Rect(bar_x, bar_y, bar_width, bar_height)
                    pygame.draw.rect(screen, (60, 60, 60), bg_rect, border_radius=4)
                    pygame.draw.rect(screen, (255, 215, 0), bg_rect, 2, border_radius=4)
                    
                    # BOSS血条填充（渐变效果）
                    energy_remain = each.energy / each.max_energy
                    if energy_remain > 0.7:
                        energy_color = (255, 0, 0)  # BOSS用红色
                    elif energy_remain > 0.4:
                        energy_color = (255, 69, 0)
                    else:
                        energy_color = (139, 0, 0)  # 深红色
                    
                    fill_width = int(bar_width * energy_remain)
                    if fill_width > 0:
                        fill_rect = pygame.Rect(bar_x, bar_y, fill_width, bar_height)
                        pygame.draw.rect(screen, energy_color, fill_rect, border_radius=4)
                        
                        # BOSS血条光泽效果
                        gloss_rect = pygame.Rect(bar_x, bar_y, fill_width, bar_height // 3)
                        pygame.draw.rect(screen, (255, 100, 100), gloss_rect, border_radius=4)
                    
                    # BOSS名称标签
                    boss_label = font_small.render("BOSS", True, (255, 215, 0))
                    screen.blit(boss_label, (bar_x, bar_y - 18))
                else:
                    # BOSS进入爆炸动画第一帧时结算分数（防重复）
                    if e3_destroy_index == 0 and not getattr(each, 'counted', False):
                        each.counted = True
                        enemy3_down_sound.play()
                        game_manager.add_score(2000)
                        particle_system.add_explosion(each.rect.centerx, each.rect.centery, 25)
                    screen.blit(each.destroy_images[e3_destroy_index], each.rect)
                    e3_destroy_index = (e3_destroy_index + 1) % 6
                    if e3_destroy_index == 0:
                        each.reset()

            # 当我方飞机存活状态, 正常展示
            if our_plane.active:
                # 添加飞机尾迹效果
                if not (delay % 3):  # 每3帧添加一次尾迹
                    particle_system.add_trail(our_plane.rect.centerx, our_plane.rect.bottom, 3)
                
                # 绘制改进的护盾效果
                if our_plane.shield:
                    import time
                    shield_alpha = int(150 + 50 * math.sin(time.time() * 8))  # 脉冲效果
                    shield_surface = pygame.Surface((our_plane.rect.width + 30, our_plane.rect.height + 30), pygame.SRCALPHA)
                    
                    # 外层护盾
                    pygame.draw.circle(shield_surface, (0, 255, 255, shield_alpha // 2), 
                                     (our_plane.rect.width // 2 + 15, our_plane.rect.height // 2 + 15), 
                                     our_plane.rect.width // 2 + 15, 2)
                    # 内层护盾
                    pygame.draw.circle(shield_surface, (100, 255, 255, shield_alpha), 
                                     (our_plane.rect.width // 2 + 15, our_plane.rect.height // 2 + 15), 
                                     our_plane.rect.width // 2 + 10, 3)
                    screen.blit(shield_surface, (our_plane.rect.left - 15, our_plane.rect.top - 15))
                
                # 绘制飞机（添加发光效果）
                if switch_image:
                    screen.blit(our_plane.image_one, our_plane.rect)
                else:
                    screen.blit(our_plane.image_two, our_plane.rect)
                
                # 添加飞机发光效果
                if our_plane.weapon_type != "basic":
                    glow_surface = pygame.Surface((our_plane.rect.width + 10, our_plane.rect.height + 10), pygame.SRCALPHA)
                    weapon_colors = {
                        "double": (0, 255, 255, 50),
                        "laser": (255, 0, 255, 50),
                        "missile": (255, 165, 0, 50),
                        "spread": (50, 205, 50, 50)
                    }
                    glow_color = weapon_colors.get(our_plane.weapon_type, (255, 255, 255, 50))
                    pygame.draw.rect(glow_surface, glow_color, glow_surface.get_rect(), border_radius=5)
                    screen.blit(glow_surface, (our_plane.rect.left - 5, our_plane.rect.top - 5))

                # 飞机存活的状态下才可以发射子弹
                if not (delay % 10):  # 每十帧发射一次
                    bullet_sound.play()
                    # 根据武器类型发射不同的子弹
                    if our_plane.weapon_type == "basic":
                        # 确保有足够的基础子弹
                        basic_bullets = [b for b in bullet1 if hasattr(b, 'damage') and b.damage == 1]
                        if len(basic_bullets) < 6:
                            # 补充基础子弹
                            for i in range(6 - len(basic_bullets)):
                                bullet1.append(Bullet(our_plane.rect.midtop))
                        
                        # 找到一个不活跃的基础子弹来重用
                        for b in bullet1:
                            if not b.active and (not hasattr(b, 'damage') or b.damage == 1):
                                b.reset(our_plane.rect.midtop)
                                break
                    else:
                        # 使用新武器系统
                        new_bullets = weapon_system[our_plane.weapon_type].fire(our_plane.rect.midtop)
                        for bullet in new_bullets:
                            bullet1.append(bullet)

                for b in bullet1:
                    if b.active:  # 只有激活的子弹才可能击中敌机
                        b.move()
                        
                        # 为不同类型的子弹添加特效
                        if hasattr(b, 'damage') and b.damage > 1:  # 特殊子弹
                            # 添加子弹尾迹
                            particle_system.add_trail(b.rect.centerx, b.rect.centery, 2)
                            
                            # 添加发光效果
                            glow_surface = pygame.Surface((b.rect.width + 8, b.rect.height + 8), pygame.SRCALPHA)
                            if b.damage == 3:  # 激光
                                glow_color = (255, 0, 255, 100)
                            elif b.damage == 5:  # 导弹
                                glow_color = (255, 165, 0, 100)
                            else:
                                glow_color = (0, 255, 255, 100)
                            pygame.draw.ellipse(glow_surface, glow_color, glow_surface.get_rect())
                            screen.blit(glow_surface, (b.rect.left - 4, b.rect.top - 4))
                        
                        screen.blit(b.image, b.rect)
                        
                        enemies_hit = pygame.sprite.spritecollide(b, enemies, False, pygame.sprite.collide_mask)
                        if enemies_hit:  # 如果子弹击中飞机
                            b.active = False  # 子弹损毁
                            # 添加击中特效
                            particle_system.add_sparks(b.rect.centerx, b.rect.centery, 5)
                            for e in enemies_hit:
                                if hasattr(e, 'be_hit'):
                                    e.be_hit()
                                else:
                                    e.active = False  # 小型敌机损毁

            # 毁坏状态绘制爆炸的场面
            else:
                if not (delay % 3):
                    screen.blit(our_plane.destroy_images[me_destroy_index], our_plane.rect)
                    me_destroy_index = (me_destroy_index + 1) % 4
                    if me_destroy_index == 0:
                        me_down_sound.play()
                        # 记录高分
                        new_record = game_manager.check_high_score()
                        game_state = GameState.GAME_OVER

            # 处理道具碰撞
            powerups_hit = pygame.sprite.spritecollide(our_plane, powerups, False, pygame.sprite.collide_mask)
            for powerup in powerups_hit:
                if powerup.apply_effect(our_plane):
                    powerup.active = False
                    particle_system.add_sparks(powerup.rect.centerx, powerup.rect.centery, 8)
                    
            # 更新道具
            for powerup in powerups:
                powerup.move()
                if powerup.active:
                    screen.blit(powerup.image, powerup.rect)
                    
            # 调用 pygame 实现的碰撞方法 spritecollide (我方飞机如果和敌机碰撞, 更改飞机的存活属性)
            enemies_down = pygame.sprite.spritecollide(our_plane, enemies, False, pygame.sprite.collide_mask)
            if enemies_down:
                if our_plane.take_damage():
                    particle_system.add_explosion(our_plane.rect.centerx, our_plane.rect.centery, 15)
                    for row in enemies:
                        row.active = False

            # 获得用户所有的键盘输入序列(如果用户通过键盘发出"向上"的指令,其他类似)
            key_pressed = pygame.key.get_pressed()
            if key_pressed[K_w] or key_pressed[K_UP]:
                our_plane.move_up()
            if key_pressed[K_s] or key_pressed[K_DOWN]:
                our_plane.move_down()
            if key_pressed[K_a] or key_pressed[K_LEFT]:
                our_plane.move_left()
            if key_pressed[K_d] or key_pressed[K_RIGHT]:
                our_plane.move_right()

            if delay == 0:
                delay = 60
            delay -= 1
            
            # 绘制游戏信息面板
            # 创建半透明背景
            info_panel = pygame.Surface((200, 180), pygame.SRCALPHA)
            info_panel.fill((0, 0, 0, 120))
            screen.blit(info_panel, (5, 5))
            
            # 绘制边框
            pygame.draw.rect(screen, (100, 149, 237), (5, 5, 200, 180), 2, border_radius=8)
            
            # 分数显示（特殊样式）
            score_label = font_small.render("分数", True, (255, 215, 0))
            score_value = font_medium.render(f"{game_manager.score:,}", True, (255, 255, 255))
            screen.blit(score_label, (15, 15))
            screen.blit(score_value, (15, 35))
            
            # 关卡显示
            level_text = font_small.render(f"关卡: Lv.{game_manager.level}", True, (144, 238, 144))
            screen.blit(level_text, (15, 60))
            
            # 连击显示（动态颜色）
            combo_color = (255, 69, 0) if game_manager.combo > 5 else (255, 165, 0) if game_manager.combo > 0 else (255, 255, 255)
            combo_text = font_small.render(f"连击: x{game_manager.combo}", True, combo_color)
            screen.blit(combo_text, (15, 80))
            
            # 生命值显示（图形化）
            health_label = font_small.render("生命:", True, (255, 255, 255))
            screen.blit(health_label, (15, 100))
            for i in range(our_plane.max_health):
                heart_color = (255, 0, 0) if i < our_plane.health else (100, 100, 100)
                pygame.draw.circle(screen, heart_color, (70 + i * 20, 108), 6)
                pygame.draw.circle(screen, (255, 255, 255), (70 + i * 20, 108), 6, 1)
            
            # 炸弹显示（图形化）
            bombs_label = font_small.render("炸弹:", True, (255, 255, 255))
            screen.blit(bombs_label, (15, 120))
            for i in range(our_plane.bombs):
                bomb_rect = pygame.Rect(70 + i * 18, 122, 12, 12)
                pygame.draw.rect(screen, (255, 140, 0), bomb_rect, border_radius=2)
                pygame.draw.rect(screen, (255, 255, 255), bomb_rect, 1, border_radius=2)
            
            # 武器信息（彩色显示）
            weapon_colors = {
                "basic": (255, 255, 255),
                "double": (0, 255, 255),
                "laser": (255, 0, 255),
                "missile": (255, 165, 0),
                "spread": (50, 205, 50)
            }
            weapon_color = weapon_colors.get(our_plane.weapon_type, (255, 255, 255))
            weapon_text = font_small.render(f"武器: {our_plane.weapon_type.upper()}", True, weapon_color)
            screen.blit(weapon_text, (15, 140))
            
            # 控制提示（右下角）
            hint_surface = pygame.Surface((150, 60), pygame.SRCALPHA)
            hint_surface.fill((0, 0, 0, 100))
            screen.blit(hint_surface, (bg_size[0] - 155, bg_size[1] - 65))
            
            hints = ["空格:暂停", "B:炸弹", "ESC:菜单"]
            for i, hint in enumerate(hints):
                hint_text = font_small.render(hint, True, (200, 200, 200))
                screen.blit(hint_text, (bg_size[0] - 145, bg_size[1] - 55 + i * 18))
            
            # 绘制粒子效果
            particle_system.draw(screen)

            # 清理无效子弹（保留基础子弹用于重用）
            # 只清理特殊武器的子弹，基础子弹保留用于重用
            active_bullets = []
            inactive_basic_bullets = []
            
            for b in bullet1:
                if b.active:
                    active_bullets.append(b)
                elif not hasattr(b, 'damage') or b.damage == 1:
                    # 保留不活跃的基础子弹用于重用
                    inactive_basic_bullets.append(b)
                # 特殊武器的不活跃子弹被丢弃
            
            # 限制保留的基础子弹数量
            bullet1 = active_bullets + inactive_basic_bullets[:6]

            # 清理不活跃道具
            for p in list(powerups):
                if not p.active:
                    powerups.remove(p)
            
        elif game_state == GameState.PAUSED:
            # 先绘制游戏画面，然后添加暂停覆盖层
            screen.blit(background, (0, 0))
            
            # 绘制所有游戏对象（但不更新它们的位置）
            for each in small_enemies:
                if each.active:
                    screen.blit(each.image, each.rect)
                    pygame.draw.line(screen, color_black,
                                     (each.rect.left, each.rect.top - 5),
                                     (each.rect.right, each.rect.top - 5),
                                     2)
                    energy_remain = each.energy / SmallEnemy.energy
                    if energy_remain > 0.2:
                        energy_color = color_green
                    else:
                        energy_color = color_red
                    pygame.draw.line(screen, energy_color,
                                     (each.rect.left, each.rect.top - 5),
                                     (each.rect.left + each.rect.width * energy_remain, each.rect.top - 5),
                                     2)
                else:
                    screen.blit(each.destroy_images[e1_destroy_index], each.rect)
            
            if our_plane.active:
                if switch_image:
                    screen.blit(our_plane.image_one, our_plane.rect)
                else:
                    screen.blit(our_plane.image_two, our_plane.rect)
                
                for b in bullet1:
                    if b.active:
                        screen.blit(b.image, b.rect)
            else:
                screen.blit(our_plane.destroy_images[me_destroy_index], our_plane.rect)
            
            draw_pause_overlay()
            
        elif game_state == GameState.GAME_OVER:
            draw_game_over()

        # 绘制图像并输出到屏幕上面
        pygame.display.flip()




