# Cannon Game Setup Guide

## 修复内容

1. **修复IndexError问题**：在move函数中添加了`targets_to_remove`列表初始化，解决了遍历列表时删除元素导致的索引越界错误

2. **UV配置**：配置了pyproject.toml支持uv运行环境

## 运行方式

### 方式1：直接运行（推荐）
```bash
python start_game.py
```

### 方式2：使用uv运行
1. 安装uv（需要管理员权限或允许安装到用户目录）
```bash
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

2. 使用uv运行游戏
```bash
uv run cannon
```

## 游戏操作

- 点击屏幕发射炮弹
- 收集道具获得特殊能力：
  - S: 快速射击
  - M: 多发模式
  - L: 大炮弹
  - F: 火力全开
  - R: 射速翻倍
  - B: 爆炸子弹
- 按R键重置游戏
