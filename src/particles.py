#! /usr/bin/env python
# -*- coding: utf-8 -*-

"""
    粒子效果系统
"""

import pygame
import random
import math


class Particle(pygame.sprite.Sprite):
    """粒子基类"""
    def __init__(self, x, y, color=(255, 255, 255), size=2, lifetime=1000):
        super().__init__()
        self.x = x
        self.y = y
        self.color = color
        self.size = size
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.active = True
        
        # 创建粒子表面
        self.image = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
        pygame.draw.circle(self.image, color, (size, size), size)
        self.rect = self.image.get_rect(center=(x, y))
        
    def update(self):
        """更新粒子"""
        self.lifetime -= 16  # 假设60FPS
        if self.lifetime <= 0:
            self.active = False
        else:
            # 计算透明度
            alpha = int(255 * (self.lifetime / self.max_lifetime))
            self.image.set_alpha(alpha)


class ExplosionParticle(Particle):
    """爆炸粒子"""
    def __init__(self, x, y):
        # 随机颜色（橙红色系）
        colors = [(255, 100, 0), (255, 150, 0), (255, 200, 0), (255, 50, 0)]
        color = random.choice(colors)
        size = random.randint(1, 4)
        lifetime = random.randint(500, 1000)
        
        super().__init__(x, y, color, size, lifetime)
        
        # 随机移动方向
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(1, 3)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        
    def update(self):
        """更新爆炸粒子"""
        super().update()
        if self.active:
            self.x += self.vx
            self.y += self.vy
            self.rect.center = (self.x, self.y)
            
            # 重力效果
            self.vy += 0.1


class TrailParticle(Particle):
    """尾迹粒子"""
    def __init__(self, x, y, color=(100, 100, 255)):
        size = random.randint(1, 2)
        lifetime = random.randint(200, 500)
        
        super().__init__(x, y, color, size, lifetime)
        
        # 向上移动
        self.vy = random.uniform(-2, -0.5)
        self.vx = random.uniform(-0.5, 0.5)
        
    def update(self):
        """更新尾迹粒子"""
        super().update()
        if self.active:
            self.x += self.vx
            self.y += self.vy
            self.rect.center = (self.x, self.y)


class SparkParticle(Particle):
    """火花粒子"""
    def __init__(self, x, y):
        color = (255, 255, 100)  # 黄色
        size = random.randint(1, 3)
        lifetime = random.randint(300, 600)
        
        super().__init__(x, y, color, size, lifetime)
        
        # 随机方向移动
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(2, 5)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        
    def update(self):
        """更新火花粒子"""
        super().update()
        if self.active:
            self.x += self.vx
            self.y += self.vy
            self.rect.center = (self.x, self.y)
            
            # 减速效果
            self.vx *= 0.98
            self.vy *= 0.98


class ParticleSystem:
    """粒子系统管理器"""
    def __init__(self):
        self.particles = pygame.sprite.Group()
        
    def add_explosion(self, x, y, count=20):
        """添加爆炸效果"""
        for _ in range(count):
            particle = ExplosionParticle(x, y)
            self.particles.add(particle)
            
    def add_trail(self, x, y, count=5):
        """添加尾迹效果"""
        for _ in range(count):
            particle = TrailParticle(x, y)
            self.particles.add(particle)
            
    def add_sparks(self, x, y, count=10):
        """添加火花效果"""
        for _ in range(count):
            particle = SparkParticle(x, y)
            self.particles.add(particle)
            
    def update(self):
        """更新所有粒子"""
        self.particles.update()
        # 移除不活跃的粒子（遍历快照避免跳项）
        for particle in list(self.particles):
            if not particle.active:
                self.particles.remove(particle)
                
    def draw(self, screen):
        """绘制所有粒子"""
        self.particles.draw(screen)
        
    def clear(self):
        """清空所有粒子"""
        self.particles.empty()
