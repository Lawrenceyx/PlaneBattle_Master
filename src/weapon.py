#! /usr/bin/env python
# -*- coding: utf-8 -*-

"""
    武器系统实现
"""

import pygame
import math
from config.settings import BASE_DIR
import os


class Weapon:
    """武器基类"""
    def __init__(self, damage=1, fire_rate=10, bullet_speed=30):
        self.damage = damage
        self.fire_rate = fire_rate  # 发射间隔（帧数）
        self.bullet_speed = bullet_speed
        self.last_fire_time = 0
        
    def can_fire(self, current_time):
        """检查是否可以发射"""
        return current_time - self.last_fire_time >= self.fire_rate
    
    def fire(self, position):
        """发射子弹"""
        self.last_fire_time = pygame.time.get_ticks()
        return []


class BasicWeapon(Weapon):
    """基础武器"""
    def __init__(self):
        super().__init__(damage=1, fire_rate=10, bullet_speed=30)
        
    def fire(self, position):
        """发射单发子弹"""
        if self.can_fire(pygame.time.get_ticks()):
            return [BasicBullet(position)]
        return []


class DoubleWeapon(Weapon):
    """双发武器"""
    def __init__(self):
        super().__init__(damage=1, fire_rate=8, bullet_speed=30)
        
    def fire(self, position):
        """发射双发子弹"""
        if self.can_fire(pygame.time.get_ticks()):
            bullets = []
            # 左右两发子弹
            bullets.append(BasicBullet((position[0] - 10, position[1])))
            bullets.append(BasicBullet((position[0] + 10, position[1])))
            return bullets
        return []


class LaserWeapon(Weapon):
    """激光武器"""
    def __init__(self):
        super().__init__(damage=3, fire_rate=15, bullet_speed=50)
        
    def fire(self, position):
        """发射激光"""
        if self.can_fire(pygame.time.get_ticks()):
            return [LaserBullet(position)]
        return []


class MissileWeapon(Weapon):
    """导弹武器"""
    def __init__(self):
        super().__init__(damage=5, fire_rate=20, bullet_speed=25)
        
    def fire(self, position):
        """发射导弹"""
        if self.can_fire(pygame.time.get_ticks()):
            return [MissileBullet(position)]
        return []


class SpreadWeapon(Weapon):
    """散弹武器"""
    def __init__(self):
        super().__init__(damage=1, fire_rate=12, bullet_speed=35)
        
    def fire(self, position):
        """发射散弹"""
        if self.can_fire(pygame.time.get_ticks()):
            bullets = []
            # 5发散弹，不同角度
            angles = [-30, -15, 0, 15, 30]
            for angle in angles:
                bullets.append(SpreadBullet(position, angle))
            return bullets
        return []


class BasicBullet(pygame.sprite.Sprite):
    """基础子弹"""
    def __init__(self, position):
        super().__init__()
        self.image = pygame.image.load(os.path.join(BASE_DIR, "material/image/bullet1.png"))
        self.rect = self.image.get_rect()
        self.rect.left, self.rect.top = position
        self.speed = 30
        self.active = True
        self.damage = 1
        self.mask = pygame.mask.from_surface(self.image)

    def move(self):
        """子弹移动"""
        if self.rect.top < 0:
            self.active = False
        else:
            self.rect.top -= self.speed

    def reset(self, position):
        """重置子弹"""
        self.rect.left, self.rect.top = position
        self.active = True


class LaserBullet(pygame.sprite.Sprite):
    """激光子弹"""
    def __init__(self, position):
        super().__init__()
        self.image = pygame.image.load(os.path.join(BASE_DIR, "material/image/bullet2.png"))
        self.rect = self.image.get_rect()
        self.rect.left, self.rect.top = position
        self.speed = 50
        self.active = True
        self.damage = 3
        self.mask = pygame.mask.from_surface(self.image)

    def move(self):
        """激光移动"""
        if self.rect.top < 0:
            self.active = False
        else:
            self.rect.top -= self.speed

    def reset(self, position):
        """重置激光"""
        self.rect.left, self.rect.top = position
        self.active = True


class MissileBullet(pygame.sprite.Sprite):
    """导弹子弹"""
    def __init__(self, position):
        super().__init__()
        self.image = pygame.image.load(os.path.join(BASE_DIR, "material/image/bullet1.png"))
        # 导弹更大一些
        self.image = pygame.transform.scale(self.image, (self.image.get_width() * 2, self.image.get_height() * 2))
        self.rect = self.image.get_rect()
        self.rect.left, self.rect.top = position
        self.speed = 25
        self.active = True
        self.damage = 5
        self.mask = pygame.mask.from_surface(self.image)

    def move(self):
        """导弹移动"""
        if self.rect.top < 0:
            self.active = False
        else:
            self.rect.top -= self.speed

    def reset(self, position):
        """重置导弹"""
        self.rect.left, self.rect.top = position
        self.active = True


class SpreadBullet(pygame.sprite.Sprite):
    """散弹子弹"""
    def __init__(self, position, angle):
        super().__init__()
        self.image = pygame.image.load(os.path.join(BASE_DIR, "material/image/bullet1.png"))
        self.rect = self.image.get_rect()
        self.rect.left, self.rect.top = position
        self.speed = 35
        self.angle = math.radians(angle)  # 转换为弧度
        self.active = True
        self.damage = 1
        self.mask = pygame.mask.from_surface(self.image)

    def move(self):
        """散弹移动（带角度）"""
        if self.rect.top < 0 or self.rect.left < 0 or self.rect.right > 480:
            self.active = False
        else:
            # 根据角度移动
            self.rect.top -= self.speed * math.cos(self.angle)
            self.rect.left += self.speed * math.sin(self.angle)

    def reset(self, position):
        """重置散弹"""
        self.rect.left, self.rect.top = position
        self.active = True
