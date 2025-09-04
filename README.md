# 🚀 飞机大战游戏 (PlaneBattle)

一个基于Python + Pygame开发的经典飞机大战游戏，具有完整的游戏机制、丰富的视觉效果和音效系统。

## 🎮 游戏特色

- **经典玩法**: 传统的飞机大战游戏体验
- **流畅操作**: 响应式键盘控制
- **丰富音效**: 完整的游戏音效系统
- **精美画面**: 高质量的游戏素材和动画效果
- **多样敌机**: 三种不同类型的敌机和特殊UFO
- **道具系统**: 炸弹、双重激光等增强道具
- **成就系统**: 游戏成就记录和高分榜
- **粒子效果**: 爆炸和特效系统

## 🛠️ 环境要求

- **Python**: 3.6 或更高版本
- **Pygame**: 游戏开发库
- **操作系统**: Windows / macOS / Linux

## 📦 安装依赖

```bash
# 安装依赖包
pip install -r requirements.txt

# 或者手动安装pygame
pip install pygame
```

## 🚀 快速开始

### 1. 克隆项目
```bash
git clone <repository-url>
cd PlaneBattle-master
```

### 2. 安装依赖
```bash
pip install -r requirements.txt
```

### 3. 运行游戏
```bash
python start.py
```

## 📁 项目结构

```
PlaneBattle-master/
├── bin/                          # 主程序模块
│   ├── __init__.py
│   └── main.py                   # 主体程序(关键)
├── config/                       # 配置文件
│   ├── __init__.py
│   └── settings.py               # 程序配置(配置游戏音效)
├── material/                     # 游戏素材
│   ├── image/                    # 图片资源
│   │   ├── background.png        # 游戏背景
│   │   ├── hero1.png, hero2.png  # 玩家飞机
│   │   ├── enemy*.png            # 敌机素材
│   │   ├── bullet*.png           # 子弹素材
│   │   └── ...                   # 其他游戏素材
│   └── sound/                    # 音效文件
│       ├── game_music.mp3        # 背景音乐
│       ├── bullet.wav            # 射击音效
│       ├── enemy*_down.wav       # 敌机爆炸音效
│       └── ...                   # 其他音效
├── src/                          # 核心游戏逻辑
│   ├── __init__.py
│   ├── bullet.py                 # 子弹系统实现(关键)
│   ├── enemy.py                  # 敌机系统实现(关键)
│   ├── plane.py                  # 玩家飞机实现(关键)
│   ├── game_manager.py           # 游戏管理器
│   ├── particles.py              # 粒子效果系统
│   ├── powerup.py                # 道具系统
│   └── weapon.py                 # 武器系统
├── novels/                       # 相关文档
├── start.py                      # 游戏启动入口
├── requirements.txt              # 依赖包列表
├── achievements.json             # 成就数据
├── high_scores.json              # 高分记录
├── 游戏控制说明.md                # 游戏操作说明
├── 游戏样式改进说明.md            # 样式改进文档
└── README.md                     # 项目说明文档
```

## 🎯 游戏操作

- **移动**: 使用方向键或WASD控制飞机移动
- **射击**: 空格键发射子弹
- **暂停/继续**: P键暂停/继续游戏
- **炸弹**: B键使用炸弹道具
- **退出**: ESC键退出游戏

*详细操作说明请查看 [游戏控制说明.md](游戏控制说明.md)*

## 🎨 游戏系统

### 敌机类型
- **小型敌机**: 移动速度快，血量少
- **中型敌机**: 移动适中，血量中等，可掉落道具
- **大型敌机**: 移动缓慢，血量高，击毁奖励丰厚
- **UFO**: 特殊敌机，随机出现

### 道具系统
- **炸弹**: 清除屏幕上所有敌机
- **双重激光**: 增强火力，发射双重子弹
- **生命值**: 增加玩家生命

### 计分系统
- 击毁不同敌机获得不同分数
- 连击奖励机制
- 高分榜记录
- 成就系统

## 🔧 配置说明

游戏配置文件位于 `config/settings.py`，可以调整：
- 音效开关
- 游戏难度
- 屏幕分辨率
- 帧率设置

## 📋 功能特性

### ✅ 已实现功能
- 玩家飞机控制和动画
- 多种敌机类型和AI
- 子弹发射和碰撞检测
- 道具系统（炸弹、双重激光等）
- 粒子效果和爆炸动画
- 背景音乐和音效
- 游戏暂停/继续
- 分数和生命系统
- 成就系统
- 高分榜

### 🔄 计划功能
- 更多敌机类型和BOSS战
- 关卡系统
- 更多道具类型
- 设置界面
- 存档功能

## 🎨 游戏截图

*（建议添加游戏运行截图）*

## 🤝 贡献指南

欢迎提交Issue和Pull Request来改进游戏！

1. Fork 本项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情

## 🐛 问题反馈

如遇到问题，请：
1. 查看 [游戏控制说明.md](游戏控制说明.md) 和 [游戏样式改进说明.md](游戏样式改进说明.md)
2. 提交 [Issue](../../issues) 描述问题
3. 提供错误信息和运行环境

## 🙏 致谢

感谢所有为这个项目做出贡献的开发者和提供素材资源的创作者。

---

**享受游戏！** 🎮✈️
