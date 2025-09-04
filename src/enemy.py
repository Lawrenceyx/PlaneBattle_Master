#! /usr/bin/env python
# -*- coding: utf-8 -*-

"""
    定义敌机
"""

from random import randint
import os
import pygame
from config.settings import BASE_DIR


class SmallEnemy(pygame.sprite.Sprite):
    """
    定义小飞机敌人
    """
    energy = 1

    def __init__(self, bg_size):
        super(SmallEnemy, self).__init__()
        self.image = pygame.image.load("material/image/enemy1.png")
        self.rect = self.image.get_rect()
        self.width, self.height = bg_size[0], bg_size[1]
        self.mask = pygame.mask.from_surface(self.image)  # 获取飞机图像的掩膜用以更加精确的碰撞检测
        self.speed = 2
        self.energy = SmallEnemy.energy
        # 定义敌机出现的位置, 保证敌机不会在程序已开始就立即出现
        self.rect.left, self.rect.top = (
            randint(0, self.width - self.rect.width),  randint(-5 * self.rect.height, -5),
        )
        self.active = True
        # 加载飞机损毁图片
        self.destroy_images = []
        self.destroy_images.extend(
            [
                pygame.image.load(os.path.join(BASE_DIR, "material/image/enemy1_down1.png")),
                pygame.image.load(os.path.join(BASE_DIR, "material/image/enemy1_down2.png")),
                pygame.image.load(os.path.join(BASE_DIR, "material/image/enemy1_down3.png")),
                pygame.image.load(os.path.join(BASE_DIR, "material/image/enemy1_down4.png"))
            ]
        )

    def move(self):
        """
        定义敌机的移动函数
        :return:
        """
        if self.rect.top < self.height:
            self.rect.top += self.speed
        else:
            self.reset()

    def reset(self):
        """
        当敌机向下移动出屏幕且飞机是需要进行随机出现的, 以及敌机死亡
        :return:
        """
        self.rect.left, self.rect.top = (randint(0, self.width - self.rect.width), randint(-5 * self.rect.height, 0))
        self.active = True
        self.energy = SmallEnemy.energy  # 重置能量值
        self.counted = False  # 重置计分标志


class MidEnemy(pygame.sprite.Sprite):
    """
    定义中型敌机
    """
    energy = 8

    def __init__(self, bg_size):
        super(MidEnemy, self).__init__()
        self.image = pygame.image.load(os.path.join(BASE_DIR, "material/image/enemy2.png"))
        self.rect = self.image.get_rect()
        self.width, self.height = bg_size[0], bg_size[1]
        self.mask = pygame.mask.from_surface(self.image)
        self.speed = 1
        self.energy = MidEnemy.energy
        self.max_energy = MidEnemy.energy
        # 定义敌机出现的位置
        self.rect.left, self.rect.top = (
            randint(0, self.width - self.rect.width), randint(-10 * self.rect.height, -5),
        )
        self.active = True
        self.hit = False  # 是否被击中
        self.hit_time = 0  # 被击中的时间
        self.counted = False  # 是否已计分
        
        # 加载飞机损毁图片
        self.destroy_images = []
        self.destroy_images.extend([
            pygame.image.load(os.path.join(BASE_DIR, "material/image/enemy2_down1.png")),
            pygame.image.load(os.path.join(BASE_DIR, "material/image/enemy2_down2.png")),
            pygame.image.load(os.path.join(BASE_DIR, "material/image/enemy2_down3.png")),
            pygame.image.load(os.path.join(BASE_DIR, "material/image/enemy2_down4.png"))
        ])
        
        # 加载被击中图片
        self.hit_image = pygame.image.load(os.path.join(BASE_DIR, "material/image/enemy2_hit.png"))

    def move(self):
        """定义敌机的移动函数"""
        if self.rect.top < self.height:
            self.rect.top += self.speed
        else:
            self.reset()

    def reset(self):
        """重置敌机"""
        self.rect.left, self.rect.top = (
            randint(0, self.width - self.rect.width), 
            randint(-10 * self.rect.height, -5)
        )
        self.active = True
        self.energy = self.max_energy
        self.hit = False
        self.hit_time = 0
        self.counted = False

    def be_hit(self):
        """被击中"""
        self.energy -= 1
        self.hit = True
        self.hit_time = pygame.time.get_ticks()
        if self.energy <= 0:
            self.active = False
            self.counted = False  # 击毁瞬间尚未计分


class BigEnemy(pygame.sprite.Sprite):
    """
    定义大型敌机（BOSS）
    """
    energy = 20

    def __init__(self, bg_size):
        super(BigEnemy, self).__init__()
        self.image = pygame.image.load(os.path.join(BASE_DIR, "material/image/enemy3_n1.png"))
        self.rect = self.image.get_rect()
        self.width, self.height = bg_size[0], bg_size[1]
        self.mask = pygame.mask.from_surface(self.image)
        self.speed = 1
        self.energy = BigEnemy.energy
        self.max_energy = BigEnemy.energy
        # BOSS从屏幕上方中央出现
        self.rect.left, self.rect.top = (
            (self.width - self.rect.width) // 2, -self.rect.height
        )
        self.active = True
        self.hit = False
        self.hit_time = 0
        self.move_direction = 1  # 移动方向：1向右，-1向左
        self.move_distance = 0  # 移动距离
        self.counted = False  # 是否已计分
        
        # 加载飞机损毁图片
        self.destroy_images = []
        self.destroy_images.extend([
            pygame.image.load(os.path.join(BASE_DIR, "material/image/enemy3_down1.png")),
            pygame.image.load(os.path.join(BASE_DIR, "material/image/enemy3_down2.png")),
            pygame.image.load(os.path.join(BASE_DIR, "material/image/enemy3_down3.png")),
            pygame.image.load(os.path.join(BASE_DIR, "material/image/enemy3_down4.png")),
            pygame.image.load(os.path.join(BASE_DIR, "material/image/enemy3_down5.png")),
            pygame.image.load(os.path.join(BASE_DIR, "material/image/enemy3_down6.png"))
        ])
        
        # 加载被击中图片
        self.hit_image = pygame.image.load(os.path.join(BASE_DIR, "material/image/enemy3_hit.png"))
        
        # 加载正常状态图片
        self.normal_images = [
            pygame.image.load(os.path.join(BASE_DIR, "material/image/enemy3_n1.png")),
            pygame.image.load(os.path.join(BASE_DIR, "material/image/enemy3_n2.png"))
        ]
        self.image_index = 0
        self.image_switch_time = 0

    def move(self):
        """BOSS移动模式：左右摆动"""
        if self.rect.top < self.height // 3:  # 先移动到屏幕上方1/3处
            self.rect.top += self.speed
        else:
            # 左右摆动
            self.rect.left += self.move_direction * self.speed
            self.move_distance += self.speed
            
            # 到达边界时改变方向
            if self.rect.left <= 0 or self.rect.right >= self.width:
                self.move_direction *= -1
                self.move_distance = 0

    def reset(self):
        """重置BOSS"""
        self.rect.left, self.rect.top = (
            (self.width - self.rect.width) // 2, -self.rect.height
        )
        self.active = True
        self.energy = self.max_energy
        self.hit = False
        self.hit_time = 0
        self.move_direction = 1
        self.move_distance = 0
        self.counted = False

    def be_hit(self):
        """被击中"""
        self.energy -= 1
        self.hit = True
        self.hit_time = pygame.time.get_ticks()
        if self.energy <= 0:
            self.active = False
            self.counted = False  # 击毁瞬间尚未计分

    def update_image(self):
        """更新BOSS图片（闪烁效果）"""
        current_time = pygame.time.get_ticks()
        if current_time - self.image_switch_time > 200:  # 每200ms切换一次
            self.image_index = (self.image_index + 1) % len(self.normal_images)
            self.image = self.normal_images[self.image_index]
            self.image_switch_time = current_time


