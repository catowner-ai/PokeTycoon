# -*- coding: utf-8 -*-
"""
Created on Tue Nov  4 11:58:07 2025

@author: USER
"""

import pygame
import random
import sys

# 初始化 Pygame
pygame.init()

# --- 顏色定義 (Colors) ---
COLOR_WHITE = (255, 255, 255)  # 白色
COLOR_BLACK = (0, 0, 0)        # 黑色
COLOR_RED = (200, 50, 50)      # 紅色
COLOR_GREEN = (50, 200, 50)    # 綠色
COLOR_BLUE = (50, 50, 200)     # 藍色 (背景)
COLOR_YELLOW = (255, 255, 100)  # 黃色 (文字)
COLOR_GREY = (150, 150, 150)    # 灰色 (UI 邊框)
COLOR_DARK_GREY = (50, 50, 50)  # 深灰色 (選單背景)
COLOR_HEALTHY = (0, 255, 0)    # 滿血綠
COLOR_HURT = (255, 165, 0)     # 受傷橘
COLOR_CRITICAL = (255, 0, 0)   # 危險紅

# --- 遊戲設定 (Game Settings) ---
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
GAME_TITLE = "簡化寶可夢戰鬥模擬器"
FONT_SIZE_L = 48
FONT_SIZE_M = 32
FONT_SIZE_S = 24

# 設置螢幕
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption(GAME_TITLE)

# 字體設置 (使用系統默認字體)
font_l = pygame.font.Font(None, FONT_SIZE_L)
font_m = pygame.font.Font(None, FONT_SIZE_M)
font_s = pygame.font.Font(None, FONT_SIZE_S)

# 時鐘用於控制幀率
clock = pygame.time.Clock()
FPS = 30

# --- 寶可夢類別 (Pokemon Class) ---
class Pokemon:
    def __init__(self, name, max_hp, attack, defense, special):
        self.name = name
        self.max_hp = max_hp
        self.current_hp = max_hp
        self.attack = attack
        self.defense = defense
        self.special = special
        self.is_fainted = False

    def take_damage(self, damage):
        self.current_hp = max(0, self.current_hp - damage)
        if self.current_hp == 0:
            self.is_fainted = True

    def heal(self, amount):
        self.current_hp = min(self.max_hp, self.current_hp + amount)

# --- 遊戲對象初始化 (Game Object Initialization) ---
# 玩家寶可夢 (Player's Pokemon)
player_mon = Pokemon("皮卡丘", 150, 30, 15, 45)
# 敵方寶可夢 (Enemy's Pokemon)
enemy_mon = Pokemon("妙蛙種子", 180, 25, 20, 35)

# --- 戰鬥狀態 (Battle State) ---
game_state = "PLAYER_TURN" # 狀態: PLAYER_TURN, ENEMY_TURN, END
message = f"戰鬥開始! {player_mon.name} vs {enemy_mon.name}"

# --- UI 元素定義 (UI Element Definitions) ---

# 選單按鈕區域 (Menu Button Area)
MENU_RECT = pygame.Rect(0, SCREEN_HEIGHT - 150, SCREEN_WIDTH, 150)

# 訊息框區域 (Message Box Area)
MESSAGE_RECT = pygame.Rect(0, SCREEN_HEIGHT - 150, SCREEN_WIDTH * 0.5, 150)

# 戰鬥選單按鈕 (Battle Menu Buttons)
BUTTON_WIDTH = 180
BUTTON_HEIGHT = 60
BUTTONS = [
    {"text": "攻擊 (物理)", "action": "ATTACK", "rect": pygame.Rect(SCREEN_WIDTH * 0.5 + 20, SCREEN_HEIGHT - 140, BUTTON_WIDTH, BUTTON_HEIGHT)},
    {"text": "特殊 (特攻)", "action": "SPECIAL", "rect": pygame.Rect(SCREEN_WIDTH * 0.5 + 20 + BUTTON_WIDTH + 20, SCREEN_HEIGHT - 140, BUTTON_WIDTH, BUTTON_HEIGHT)},
    {"text": "治癒 (自補)", "action": "HEAL", "rect": pygame.Rect(SCREEN_WIDTH * 0.5 + 20, SCREEN_HEIGHT - 140 + BUTTON_HEIGHT + 10, BUTTON_WIDTH, BUTTON_HEIGHT)},
    {"text": "逃跑 (結束)", "action": "RUN", "rect": pygame.Rect(SCREEN_WIDTH * 0.5 + 20 + BUTTON_WIDTH + 20, SCREEN_HEIGHT - 140 + BUTTON_HEIGHT + 10, BUTTON_WIDTH, BUTTON_HEIGHT)}
]

# --- 輔助繪圖函數 (Helper Drawing Functions) ---

def draw_text(surface, text, font, color, x, y, center=False):
    """在指定位置繪製文字."""
    text_surface = font.render(text, True, color)
    if center:
        rect = text_surface.get_rect(center=(x, y))
        surface.blit(text_surface, rect)
    else:
        surface.blit(text_surface, (x, y))

def draw_health_bar(surface, mon, x, y, width, height):
    """繪製寶可夢的 HP 條."""
    # HP 條背景
    pygame.draw.rect(surface, COLOR_GREY, (x, y, width, height), 2)
    
    # 計算當前 HP 比例
    health_ratio = mon.current_hp / mon.max_hp
    current_width = int(width * health_ratio)

    # 選擇 HP 條顏色 (滿血綠, 受傷橘, 危險紅)
    if health_ratio > 0.5:
        color = COLOR_HEALTHY
    elif health_ratio > 0.2:
        color = COLOR_HURT
    else:
        color = COLOR_CRITICAL
        
    # 繪製 HP 條
    pygame.draw.rect(surface, color, (x, y, current_width, height))
    
    # 繪製 HP 數字
    hp_text = f"HP: {mon.current_hp} / {mon.max_hp}"
    draw_text(surface, hp_text, font_s, COLOR_BLACK, x + width / 2, y + height / 2, center=True)

def draw_button(surface, rect, text, font, color_bg, color_text):
    """繪製帶有文字的按鈕."""
    # 繪製按鈕背景 (圓角矩形)
    pygame.draw.rect(surface, color_bg, rect, border_radius=10)
    # 繪製按鈕文字
    draw_text(surface, text, font, color_text, rect.centerx, rect.centery, center=True)

def draw_battle_scene():
    """繪製整個戰鬥場景的 UI."""
    screen.fill(COLOR_BLUE) # 戰場背景

    # ----------------------------------------------------
    # 1. 敵方寶可夢顯示區 (Enemy Pokemon Display Area)
    # ----------------------------------------------------
    
    # 繪製敵方寶可夢的圖標/佔位符 (使用圓圈)
    # 圓心: (SCREEN_WIDTH * 0.75, 150)
    pygame.draw.circle(screen, COLOR_RED, (int(SCREEN_WIDTH * 0.75), 150), 60)
    draw_text(screen, enemy_mon.name[0], font_l, COLOR_WHITE, int(SCREEN_WIDTH * 0.75), 150, center=True)
    
    # 繪製敵方資訊框
    enemy_info_x = 50
    enemy_info_y = 50
    draw_text(screen, enemy_mon.name, font_m, COLOR_BLACK, enemy_info_x + 5, enemy_info_y + 5)
    draw_health_bar(screen, enemy_mon, enemy_info_x + 5, enemy_info_y + 40, 250, 25)

    # ----------------------------------------------------
    # 2. 玩家寶可夢顯示區 (Player Pokemon Display Area)
    # ----------------------------------------------------
    
    # 繪製玩家寶可夢的圖標/佔位符 (使用圓圈)
    # 圓心: (SCREEN_WIDTH * 0.25, 400)
    pygame.draw.circle(screen, COLOR_GREEN, (int(SCREEN_WIDTH * 0.25), 400), 70)
    draw_text(screen, player_mon.name[0], font_l, COLOR_BLACK, int(SCREEN_WIDTH * 0.25), 400, center=True)
    
    # 繪製玩家資訊框
    player_info_x = SCREEN_WIDTH - 300
    player_info_y = 350
    draw_text(screen, player_mon.name, font_m, COLOR_BLACK, player_info_x + 5, player_info_y + 5)
    draw_health_bar(screen, player_mon, player_info_x + 5, player_info_y + 40, 250, 25)

    # ----------------------------------------------------
    # 3. 戰鬥選單及訊息框 (Menu and Message Box)
    # ----------------------------------------------------
    
    # 繪製選單區塊背景
    pygame.draw.rect(screen, COLOR_GREY, MENU_RECT)
    pygame.draw.rect(screen, COLOR_DARK_GREY, MENU_RECT, 5) # 外框

    # 繪製訊息框 (左側)
    pygame.draw.rect(screen, COLOR_WHITE, MESSAGE_RECT)
    pygame.draw.rect(screen, COLOR_BLACK, MESSAGE_RECT, 3) # 外框
    draw_text(screen, message, font_m, COLOR_BLACK, 20, SCREEN_HEIGHT - 120)

    # 繪製按鈕 (右側)
    if game_state == "PLAYER_TURN":
        for button in BUTTONS:
            color = COLOR_GREEN if button["action"] == "HEAL" else COLOR_RED
            draw_button(screen, button["rect"], button["text"], font_m, color, COLOR_WHITE)
    elif game_state == "END":
        # 遊戲結束時顯示重新開始按鈕
        restart_rect = pygame.Rect(SCREEN_WIDTH * 0.5 + 100, SCREEN_HEIGHT - 100, 200, 80)
        draw_button(screen, restart_rect, "重新開始", font_l, COLOR_YELLOW, COLOR_BLACK)
        BUTTONS_END = [{"action": "RESTART", "rect": restart_rect}]
        return BUTTONS_END
    
    return BUTTONS

# --- 戰鬥邏輯函數 (Battle Logic Functions) ---

def player_move(action):
    """處理玩家的回合動作."""
    global game_state, message

    if player_mon.is_fainted or enemy_mon.is_fainted:
        game_state = "END"
        return

    damage = 0
    heal_amount = 0
    
    if action == "ATTACK":
        # 物理攻擊
        base_damage = player_mon.attack
        damage = max(1, base_damage + random.randint(-5, 5) - enemy_mon.defense)
        enemy_mon.take_damage(damage)
        message = f"{player_mon.name} 使用 攻擊! 造成 {damage} 傷害."
        
    elif action == "SPECIAL":
        # 特殊攻擊
        base_damage = player_mon.special
        damage = max(1, base_damage + random.randint(-8, 8) - enemy_mon.defense // 2)
        enemy_mon.take_damage(damage)
        message = f"{player_mon.name} 使用 特殊攻擊! 造成 {damage} 傷害."
        
    elif action == "HEAL":
        # 自我治癒
        heal_amount = random.randint(30, 50)
        player_mon.heal(heal_amount)
        message = f"{player_mon.name} 進行 治癒! 回復 {heal_amount} HP."
        
    elif action == "RUN":
        message = f"{player_mon.name} 逃跑了! 戰鬥結束."
        game_state = "END"
        return

    # 檢查戰鬥是否結束
    if enemy_mon.is_fainted:
        message = f"敵方的 {enemy_mon.name} 倒下了! 你贏了!"
        game_state = "END"
    else:
        game_state = "ENEMY_TURN"

def enemy_move():
    """處理敵方的回合動作 (簡單 AI)."""
    global game_state, message
    
    if player_mon.is_fainted or enemy_mon.is_fainted:
        game_state = "END"
        return

    # 敵方隨機選擇攻擊方式
    if random.choice([True, False]): # 50% 機率物理攻擊
        base_damage = enemy_mon.attack
        damage = max(1, base_damage + random.randint(-5, 5) - player_mon.defense)
        player_mon.take_damage(damage)
        message = f"敵方 {enemy_mon.name} 使用 攻擊! 造成 {damage} 傷害."
    else: # 50% 機率特殊攻擊
        base_damage = enemy_mon.special
        damage = max(1, base_damage + random.randint(-8, 8) - player_mon.defense // 2)
        player_mon.take_damage(damage)
        message = f"敵方 {enemy_mon.name} 使用 特殊攻擊! 造成 {damage} 傷害."

    # 檢查戰鬥是否結束
    if player_mon.is_fainted:
        message = f"你的 {player_mon.name} 倒下了! 你輸了..."
        game_state = "END"
    else:
        # 等待一小段時間讓玩家看清訊息
        pygame.time.delay(1000) 
        game_state = "PLAYER_TURN"

def restart_game():
    """重置遊戲狀態和寶可夢 HP."""
    global player_mon, enemy_mon, game_state, message
    
    # 重新創建寶可夢 (確保是新的實例)
    player_mon = Pokemon("皮卡丘", 150, 30, 15, 45)
    enemy_mon = Pokemon("妙蛙種子", 180, 25, 20, 35)
    
    game_state = "PLAYER_TURN"
    message = f"新戰鬥開始! {player_mon.name} vs {enemy_mon.name}"


# --- 主遊戲迴圈 (Main Game Loop) ---

running = True
buttons_to_check = []

while running:
    # 1. 處理輸入事件
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            sys.exit()

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mouse_pos = event.pos
            
            # 檢查按鈕點擊
            for button in buttons_to_check:
                if button["rect"].collidepoint(mouse_pos):
                    action = button["action"]
                    
                    if game_state == "PLAYER_TURN":
                        player_move(action)
                    elif game_state == "END" and action == "RESTART":
                        restart_game()


    # 2. 處理遊戲邏輯
    if game_state == "ENEMY_TURN":
        # 敵方回合邏輯 (延遲執行，避免瞬間完成)
        enemy_move()
    
    # 3. 繪製
    buttons_to_check = draw_battle_scene() # 繪製場景並返回當前回合的按鈕

    # 4. 更新畫面
    pygame.display.flip()

    # 控制幀率
    clock.tick(FPS)

# 退出 Pygame
pygame.quit()
