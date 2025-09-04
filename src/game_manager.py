#! /usr/bin/env python
# -*- coding: utf-8 -*-

"""
    游戏管理系统
"""

import pygame
import json
import os
from datetime import datetime


class GameManager:
    """游戏管理器"""
    def __init__(self):
        self.score = 0
        self.level = 1
        self.combo = 0
        self.max_combo = 0
        self.combo_timer = 0
        self.combo_timeout = 2000  # 2秒连击超时
        
        # 敌机生成控制
        self.enemy_spawn_timer = 0
        self.enemy_spawn_interval = 2000  # 2秒生成一次敌机
        self.boss_spawn_timer = 0
        self.boss_spawn_interval = 30000  # 30秒生成一次BOSS
        
        # 道具生成控制
        self.powerup_spawn_timer = 0
        self.powerup_spawn_interval = 10000  # 10秒生成一次道具
        
        # 游戏状态
        self.game_start_time = 0
        self.last_enemy_kill_time = 0
        
        # 高分榜
        self.high_scores = self.load_high_scores()
        
        # 成就系统
        self.achievements = self.load_achievements()
        
    def start_game(self):
        """开始游戏"""
        self.score = 0
        self.level = 1
        self.combo = 0
        self.max_combo = 0
        self.combo_timer = 0
        self.game_start_time = pygame.time.get_ticks()
        self.last_enemy_kill_time = 0
        
    def add_score(self, points):
        """添加分数"""
        # 连击加成
        combo_multiplier = 1 + (self.combo * 0.1)
        final_points = int(points * combo_multiplier)
        self.score += final_points
        
        # 更新连击
        self.combo += 1
        self.max_combo = max(self.max_combo, self.combo)
        self.combo_timer = pygame.time.get_ticks()
        
        # 检查成就
        self.check_achievements()
        
    def update_combo(self):
        """更新连击状态"""
        current_time = pygame.time.get_ticks()
        if current_time - self.combo_timer > self.combo_timeout:
            self.combo = 0
            
    def get_level(self):
        """获取当前关卡"""
        # 根据分数计算关卡
        new_level = 1 + (self.score // 1000)
        if new_level > self.level:
            self.level = new_level
            return True  # 关卡提升
        return False
        
    def should_spawn_enemy(self):
        """检查是否应该生成敌机"""
        current_time = pygame.time.get_ticks()
        if current_time - self.enemy_spawn_timer > self.enemy_spawn_interval:
            self.enemy_spawn_timer = current_time
            # 根据关卡调整生成间隔
            self.enemy_spawn_interval = max(1000, 2000 - (self.level * 100))
            return True
        return False
        
    def should_spawn_boss(self):
        """检查是否应该生成BOSS"""
        current_time = pygame.time.get_ticks()
        if current_time - self.boss_spawn_timer > self.boss_spawn_interval:
            self.boss_spawn_timer = current_time
            return True
        return False
        
    def should_spawn_powerup(self):
        """检查是否应该生成道具"""
        current_time = pygame.time.get_ticks()
        if current_time - self.powerup_spawn_timer > self.powerup_spawn_interval:
            self.powerup_spawn_timer = current_time
            return True
        return False
        
    def check_high_score(self):
        """检查是否创造新纪录"""
        if self.score > 0:
            # 添加到高分榜
            score_entry = {
                'score': self.score,
                'level': self.level,
                'max_combo': self.max_combo,
                'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            self.high_scores.append(score_entry)
            self.high_scores.sort(key=lambda x: x['score'], reverse=True)
            self.high_scores = self.high_scores[:10]  # 只保留前10名
            self.save_high_scores()
            
            # 检查是否是新纪录
            return self.high_scores[0]['score'] == self.score
        return False
        
    def load_high_scores(self):
        """加载高分榜"""
        try:
            if os.path.exists('high_scores.json'):
                with open('high_scores.json', 'r', encoding='utf-8') as f:
                    return json.load(f)
        except:
            pass
        return []
        
    def save_high_scores(self):
        """保存高分榜"""
        try:
            with open('high_scores.json', 'w', encoding='utf-8') as f:
                json.dump(self.high_scores, f, ensure_ascii=False, indent=2)
        except:
            pass
            
    def load_achievements(self):
        """加载成就"""
        try:
            if os.path.exists('achievements.json'):
                with open('achievements.json', 'r', encoding='utf-8') as f:
                    return json.load(f)
        except:
            pass
        return {
            'first_kill': False,
            'combo_master': False,
            'score_hunter': False,
            'survivor': False,
            'boss_killer': False
        }
        
    def save_achievements(self):
        """保存成就"""
        try:
            with open('achievements.json', 'w', encoding='utf-8') as f:
                json.dump(self.achievements, f, ensure_ascii=False, indent=2)
        except:
            pass
            
    def check_achievements(self):
        """检查成就"""
        # 首次击杀
        if self.score > 0 and not self.achievements['first_kill']:
            self.achievements['first_kill'] = True
            self.save_achievements()
            
        # 连击大师
        if self.max_combo >= 10 and not self.achievements['combo_master']:
            self.achievements['combo_master'] = True
            self.save_achievements()
            
        # 分数猎人
        if self.score >= 5000 and not self.achievements['score_hunter']:
            self.achievements['score_hunter'] = True
            self.save_achievements()
            
        # 生存者
        if self.level >= 5 and not self.achievements['survivor']:
            self.achievements['survivor'] = True
            self.save_achievements()
            
    def get_achievement_text(self):
        """获取成就文本"""
        achievements = []
        if self.achievements['first_kill']:
            achievements.append("首次击杀")
        if self.achievements['combo_master']:
            achievements.append("连击大师")
        if self.achievements['score_hunter']:
            achievements.append("分数猎人")
        if self.achievements['survivor']:
            achievements.append("生存者")
        return achievements
