#! /usr/bin/env python
# -*- coding: utf-8 -*-

"""
    创建飞机
    在pygame中, 所有可移动的对象均叫可看作一个精灵(sprite)
    该类并实现了碰撞方法 spritecollide
    我方飞机和敌方飞机指定掩膜属性以及生存状态标志位 添加 self.mask 属性(可以实现更精准的碰撞效果)
"""
from config.settings import BASE_DIR

import os
import pygame


class OurPlane(pygame.sprite.Sprite):

    def __init__(self, bg_size):
        super(OurPlane, self).__init__()
        # 确定我方飞机背景图(有两张，可以让它们不停的切换，形成动态效果)
        self.image_one = pygame.image.load(os.path.join(BASE_DIR, "material/image/hero1.png"))
        self.image_two = pygame.image.load(os.path.join(BASE_DIR, "material/image/hero2.png"))
        # 获取我方飞机的位置
        self.rect = self.image_one.get_rect()
        # 本地化背景图片的尺寸
        self.width, self.height = bg_size[0], bg_size[1]
        # 获取飞机图像的掩膜用以更加精确的碰撞检测
        self.mask = pygame.mask.from_surface(self.image_one)
        # 定义飞机初始化位置，底部预留60像素
        self.rect.left, self.rect.top = (self.width - self.rect.width) // 2, (self.height - self.rect.height - 60)
        # 设置飞机移动速度
        self.speed = 10
        self.original_speed = 10
        # 设置飞机存活状态(True为存活, False为死亡)
        self.active = True
        
        # 新增属性
        self.health = 3
        self.max_health = 3
        self.shield = False
        self.shield_time = 0
        self.weapon_type = "basic"
        self.weapon_time = 0
        self.speed_boost = False
        self.speed_boost_time = 0
        self.bombs = 3
        
        # 加载飞机损毁图片
        self.destroy_images = []
        self.destroy_images.extend(
            [
                pygame.image.load(os.path.join(BASE_DIR, "material/image/hero_blowup_n1.png")),
                pygame.image.load(os.path.join(BASE_DIR, "material/image/hero_blowup_n2.png")),
                pygame.image.load(os.path.join(BASE_DIR, "material/image/hero_blowup_n3.png")),
                pygame.image.load(os.path.join(BASE_DIR, "material/image/hero_blowup_n4.png")),
            ]
        )

    def move_up(self):
        """
        飞机向上移动的操作函数，其余移动函数方法类似
        """
        if self.rect.top > 0:  # 如果飞机尚未移动出背景区域
            self.rect.top -= self.speed
        else:  # 若即将移动出背景区域，则及时纠正为背景边缘位置
            self.rect.top = 0

    def move_down(self):
        """
        飞机向下移动
        """
        if self.rect.bottom < self.height - 60:
            self.rect.top += self.speed
        else:
            self.rect.bottom = self.height - 60

    def move_left(self):
        """
        飞机向左移动
        """
        if self.rect.left > 0:
            self.rect.left -= self.speed
        else:
            self.rect.left = 0

    def move_right(self):
        """
        飞机向右移动
        """
        if self.rect.right < self.width:
            self.rect.right += self.speed
        else:
            self.rect.right = self.width

    def reset(self):
        # 初始化飞机(飞机挂了, 初始化到初始位置)
        self.rect.left, self.rect.top = (self.width - self.rect.width) // 2, (self.height - self.rect.height - 60)
        # 重置飞机的存活状态
        self.active = True
        # 重置所有属性
        self.health = self.max_health
        self.shield = False
        self.shield_time = 0
        self.weapon_type = "basic"
        self.weapon_time = 0
        self.speed_boost = False
        self.speed_boost_time = 0
        self.speed = self.original_speed
        self.bombs = 3
        
    def take_damage(self):
        """受到伤害"""
        if self.shield:
            return False  # 护盾保护，不受伤害
        self.health -= 1
        if self.health <= 0:
            self.active = False
        return True
        
    def update_effects(self):
        """更新各种效果"""
        current_time = pygame.time.get_ticks()
        
        # 更新护盾
        if self.shield and current_time - self.shield_time > 10000:  # 10秒
            self.shield = False
            
        # 更新武器升级
        if self.weapon_type != "basic" and current_time - self.weapon_time > 15000:  # 15秒
            self.weapon_type = "basic"
            
        # 更新速度提升
        if self.speed_boost and current_time - self.speed_boost_time > 8000:  # 8秒
            self.speed_boost = False
            self.speed = self.original_speed
            
    def use_bomb(self):
        """使用炸弹"""
        if self.bombs > 0:
            self.bombs -= 1
            return True
        return False



