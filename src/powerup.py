#! /usr/bin/env python
# -*- coding: utf-8 -*-

"""
    道具系统实现
"""

import pygame
import random
from config.settings import BASE_DIR
import os


class PowerUp(pygame.sprite.Sprite):
    """道具基类"""
    def __init__(self, bg_size, powerup_type):
        super().__init__()
        self.bg_size = bg_size
        self.width, self.height = bg_size[0], bg_size[1]
        self.powerup_type = powerup_type
        self.speed = 2
        self.active = True
        self.duration = 0  # 持续时间（毫秒）
        self.start_time = 0
        # 提前创建一个占位的表面与矩形，避免子类尚未设置 rect 就访问
        self.image = pygame.Surface((1, 1), pygame.SRCALPHA)
        self.rect = self.image.get_rect()
        
        # 设置初始位置
        self.rect.left = random.randint(0, self.width - self.rect.width)
        self.rect.top = -self.rect.height
        
    def move(self):
        """道具移动"""
        if self.rect.top < self.height:
            self.rect.top += self.speed
        else:
            self.active = False
            
    def apply_effect(self, player):
        """应用道具效果"""
        pass
        
    def is_expired(self):
        """检查道具是否过期"""
        if self.duration > 0:
            return pygame.time.get_ticks() - self.start_time > self.duration
        return False


class HealthPowerUp(PowerUp):
    """生命恢复道具"""
    def __init__(self, bg_size):
        super().__init__(bg_size, "health")
        self.image = pygame.image.load(os.path.join(BASE_DIR, "material/image/life.png"))
        self.rect = self.image.get_rect()
        self.rect.left = random.randint(0, self.width - self.rect.width)
        self.rect.top = -self.rect.height
        self.mask = pygame.mask.from_surface(self.image)
        
    def apply_effect(self, player):
        """恢复生命值"""
        if hasattr(player, 'health'):
            player.health = min(player.max_health, player.health + 1)
        return True


class ShieldPowerUp(PowerUp):
    """护盾道具"""
    def __init__(self, bg_size):
        super().__init__(bg_size, "shield")
        # 使用炸弹图片作为护盾道具
        self.image = pygame.image.load(os.path.join(BASE_DIR, "material/image/bomb.png"))
        self.rect = self.image.get_rect()
        self.rect.left = random.randint(0, self.width - self.rect.width)
        self.rect.top = -self.rect.height
        self.mask = pygame.mask.from_surface(self.image)
        self.duration = 10000  # 10秒护盾
        
    def apply_effect(self, player):
        """激活护盾"""
        if hasattr(player, 'shield'):
            player.shield = True
            player.shield_time = pygame.time.get_ticks()
        return True


class WeaponUpgradePowerUp(PowerUp):
    """武器升级道具"""
    def __init__(self, bg_size, weapon_type="double"):
        super().__init__(bg_size, f"weapon_{weapon_type}")
        self.weapon_type = weapon_type
        # 使用UFO图片作为武器升级道具
        if weapon_type == "laser":
            self.image = pygame.image.load(os.path.join(BASE_DIR, "material/image/ufo1.png"))
        elif weapon_type == "missile":
            self.image = pygame.image.load(os.path.join(BASE_DIR, "material/image/ufo2.png"))
        else:
            self.image = pygame.image.load(os.path.join(BASE_DIR, "material/image/ufo1.png"))
            
        self.rect = self.image.get_rect()
        self.rect.left = random.randint(0, self.width - self.rect.width)
        self.rect.top = -self.rect.height
        self.mask = pygame.mask.from_surface(self.image)
        self.duration = 15000  # 15秒武器升级
        
    def apply_effect(self, player):
        """升级武器"""
        if hasattr(player, 'weapon_type'):
            player.weapon_type = self.weapon_type
            player.weapon_time = pygame.time.get_ticks()
        return True


class SpeedPowerUp(PowerUp):
    """速度提升道具"""
    def __init__(self, bg_size):
        super().__init__(bg_size, "speed")
        # 使用UFO图片作为速度道具
        self.image = pygame.image.load(os.path.join(BASE_DIR, "material/image/ufo2.png"))
        self.rect = self.image.get_rect()
        self.rect.left = random.randint(0, self.width - self.rect.width)
        self.rect.top = -self.rect.height
        self.mask = pygame.mask.from_surface(self.image)
        self.duration = 8000  # 8秒速度提升
        
    def apply_effect(self, player):
        """提升移动速度"""
        if hasattr(player, 'speed_boost'):
            player.speed_boost = True
            player.speed_boost_time = pygame.time.get_ticks()
            player.original_speed = player.speed
            player.speed = min(player.speed * 1.5, 15)  # 最多提升到15
        return True


class BombPowerUp(PowerUp):
    """炸弹道具"""
    def __init__(self, bg_size):
        super().__init__(bg_size, "bomb")
        self.image = pygame.image.load(os.path.join(BASE_DIR, "material/image/bomb.png"))
        self.rect = self.image.get_rect()
        self.rect.left = random.randint(0, self.width - self.rect.width)
        self.rect.top = -self.rect.height
        self.mask = pygame.mask.from_surface(self.image)
        
    def apply_effect(self, player):
        """增加炸弹数量"""
        if hasattr(player, 'bombs'):
            player.bombs += 1
        return True


def create_random_powerup(bg_size):
    """随机创建道具"""
    powerup_types = [
        ("health", HealthPowerUp),
        ("shield", ShieldPowerUp),
        ("weapon_double", lambda bg: WeaponUpgradePowerUp(bg, "double")),
        ("weapon_laser", lambda bg: WeaponUpgradePowerUp(bg, "laser")),
        ("weapon_missile", lambda bg: WeaponUpgradePowerUp(bg, "missile")),
        ("speed", SpeedPowerUp),
        ("bomb", BombPowerUp),
    ]
    
    # 随机选择道具类型
    powerup_type, powerup_class = random.choice(powerup_types)
    return powerup_class(bg_size)
