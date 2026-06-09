import tkinter as tk
from tkinter import *
import random
import math

class DodgingGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Furious Dodging Car - Pixel Edition")
        self.root.geometry("800x700")
        self.root.resizable(False, False)
        self.root.configure(bg='#1a1a2e')
        
        # Setup canvas dengan background gradasi
        self.canvas = Canvas(root, width=800, height=700, bg='#1a1a2e', highlightthickness=0)
        self.canvas.pack()
        
        # Variabel game
        self.jalur = [200, 350, 500]  # 3 jalur untuk mobil
        self.jarak = 0
        self.kecepatan = 3
        self.game_over = False
        self.menang = False
        self.paused = False
        
        # Variabel untuk smooth movement
        self.move_left = False
        self.move_right = False
        self.move_up = False
        self.move_down = False
        self.player_speed = 8
        
        # Animasi frame
        self.frame = 0
        
        # Warna tema
        self.colors = {
            'road': '#2d2d2d',
            'road_edge': '#4a4a4a',
            'line': '#ffff00',
            'bg': '#1a1a2e',
            'score': '#00ff88',
            'speed': '#ff6b6b'
        }
        
        self.setup_road()
        self.create_pixel_cars()
        self.setup_ui()
        self.bind_controls()
        
        # Mulai game loop
        self.update_game()
        self.smooth_movement()
        
    def setup_road(self):
        """Membuat jalan dengan efek 3D"""
        # Jalan utama
        self.road = self.canvas.create_rectangle(
            150, 0, 650, 700,
            fill=self.colors['road'],
            outline=self.colors['road_edge'],
            width=3
        )
        
        # Garis tepi jalan
        self.edge_left = self.canvas.create_line(
            160, 0, 160, 700,
            fill=self.colors['road_edge'],
            width=4
        )
        self.edge_right = self.canvas.create_line(
            640, 0, 640, 700,
            fill=self.colors['road_edge'],
            width=4
        )
        
        # Garis putus-putus (multiple lines untuk efek animasi)
        self.lines = []
        for i in range(20):
            y_pos = (i * 60) % 700
            line = self.canvas.create_rectangle(
                390, y_pos,
                410, y_pos + 30,
                fill=self.colors['line'],
                outline=''
            )
            self.lines.append(line)
        
        # Efek lampu jalan
        for x in [180, 620]:
            for y in range(0, 700, 100):
                light = self.canvas.create_oval(
                    x-5, y, x+5, y+10,
                    fill='#ffaa00',
                    outline=''
                )
    
    def create_pixel_car(self, x, y, color, size=40):
        """Membuat mobil pixel art"""
        car_parts = []
        
        # Body utama
        body = self.canvas.create_rectangle(
            x, y, x+size, y+size,
            fill=color,
            outline='black',
            width=2
        )
        car_parts.append(body)
        
        # Atap (lebih kecil)
        roof = self.canvas.create_rectangle(
            x+8, y-12, x+size-8, y+8,
            fill=self.lighten_color(color, 0.7),
            outline='black',
            width=2
        )
        car_parts.append(roof)
        
        # Kaca depan
        windshield = self.canvas.create_rectangle(
            x+12, y-8, x+size-12, y+4,
            fill='#87CEEB',
            outline='black',
            width=1
        )
        car_parts.append(windshield)
        
        # Lampu depan
        headlight = self.canvas.create_oval(
            x+size-8, y+5, x+size-2, y+12,
            fill='#ffff00',
            outline='black'
        )
        car_parts.append(headlight)
        
        # Lampu belakang
        taillight = self.canvas.create_oval(
            x+2, y+5, x+8, y+12,
            fill='#ff0000',
            outline='black'
        )
        car_parts.append(taillight)
        
        # Roda
        wheel1 = self.canvas.create_oval(
            x+5, y+size-10, x+15, y+size-2,
            fill='#333333',
            outline='#666666',
            width=2
        )
        wheel2 = self.canvas.create_oval(
            x+size-15, y+size-10, x+size-5, y+size-2,
            fill='#333333',
            outline='#666666',
            width=2
        )
        car_parts.extend([wheel1, wheel2])
        
        # Velg
        rim1 = self.canvas.create_oval(
            x+7, y+size-8, x+13, y+size-4,
            fill='#cccccc',
            outline=''
        )
        rim2 = self.canvas.create_oval(
            x+size-13, y+size-8, x+size-7, y+size-4,
            fill='#cccccc',
            outline=''
        )
        car_parts.extend([rim1, rim2])
        
        return car_parts
    
    def lighten_color(self, color, factor):
        """Mencerahkan warna"""
        # Konversi warna hex ke RGB sederhana
        color_map = {
            'blue': '#4a90e2',
            'red': '#e24a4a',
            'orange': '#e2944a'
        }
        return color_map.get(color, color)
    
    def create_pixel_cars(self):
        """Membuat semua mobil pixel"""
        # Mobil player (biru)
        self.player_parts = self.create_pixel_car(350, 580, '#4a90e2', 45)
        self.player_pos = [350, 580]
        
        # Mobil musuh 1 (merah)
        start_x = random.choice(self.jalur)
        self.enemy1_parts = self.create_pixel_car(start_x, -100, '#e24a4a', 45)
        self.enemy1_pos = [start_x, -100]
        
        # Mobil musuh 2 (orange)
        start_x2 = random.choice([x for x in self.jalur if x != start_x])
        self.enemy2_parts = self.create_pixel_car(start_x2, -350, '#e2944a', 45)
        self.enemy2_pos = [start_x2, -350]
    
    def setup_ui(self):
        """Membuat UI dengan efek neon"""
        # Panel skor dengan efek glow
        self.score_frame = self.canvas.create_rectangle(
            20, 20, 200, 70,
            fill='#000000',
            outline=self.colors['score'],
            width=2
        )
        
        self.score_text = self.canvas.create_text(
            110, 45,
            text="DISTANCE: 0 KM",
            fill=self.colors['score'],
            font=('Courier', 14, 'bold'),
            tags="ui"
        )
        
        # Panel kecepatan
        self.speed_frame = self.canvas.create_rectangle(
            600, 20, 780, 70,
            fill='#000000',
            outline=self.colors['speed'],
            width=2
        )
        
        self.speed_text = self.canvas.create_text(
            690, 45,
            text="SPEED: 3",
            fill=self.colors['speed'],
            font=('Courier', 14, 'bold'),
            tags="ui"
        )
        
        # Panel kontrol
        self.control_text = self.canvas.create_text(
            400, 660,
            text="WASD or Arrow Keys | Press P to Pause | R to Restart",
            fill='#888888',
            font=('Courier', 10),
            tags="ui"
        )
    
    def move_player(self, dx, dy):
        """Move player dengan batasan"""
        new_x = self.player_pos[0] + dx
        new_y = self.player_pos[1] + dy
        
        # Batasan dalam jalur
        if 150 <= new_x <= 605:  # Sesuai ukuran jalan (150-650 minus lebar mobil 45)
            self.player_pos[0] = new_x
        if 200 <= new_y <= 630:  # Batasan vertikal
            self.player_pos[1] = new_y
        
        # Update posisi semua bagian mobil
        for i, part in enumerate(self.player_parts):
            coords = self.canvas.coords(part)
            if coords:
                self.canvas.move(part, dx, dy)
    
    def smooth_movement(self):
        """Smooth movement dengan WASD"""
        if not self.game_over and not self.menang and not self.paused:
            dx = dy = 0
            if self.move_left:
                dx = -self.player_speed
            if self.move_right:
                dx = self.player_speed
            if self.move_up:
                dy = -self.player_speed
            if self.move_down:
                dy = self.player_speed
            
            if dx != 0 or dy != 0:
                self.move_player(dx, dy)
        
        self.root.after(16, self.smooth_movement)  # ~60 FPS
    
    def move_enemy(self, enemy_parts, enemy_pos, dy):
        """Gerakkan mobil musuh"""
        enemy_pos[1] += dy
        for part in enemy_parts:
            self.canvas.move(part, 0, dy)
        return enemy_pos
    
    def check_collision(self, player_parts, enemy_parts):
        """Deteksi tabrakan dengan lebih akurat"""
        # Ambil posisi body utama mobil (index 0)
        player_coords = self.canvas.coords(player_parts[0])
        enemy_coords = self.canvas.coords(enemy_parts[0])
        
        if player_coords and enemy_coords:
            return (player_coords[0] < enemy_coords[2] and
                   player_coords[2] > enemy_coords[0] and
                   player_coords[1] < enemy_coords[3] and
                   player_coords[3] > enemy_coords[1])
        return False
    
    def show_game_over(self):
        """Tampilkan layar game over"""
        self.canvas.create_rectangle(
            200, 250, 600, 450,
            fill='#000000',
            outline='#ff0000',
            width=3,
            tags="overlay"
        )
        
        self.canvas.create_text(
            400, 300,
            text="GAME OVER!",
            fill='#ff0000',
            font=('Courier', 36, 'bold'),
            tags="overlay"
        )
        
        self.canvas.create_text(
            400, 350,
            text=f"Final Distance: {self.jarak} KM",
            fill='#ffffff',
            font=('Courier', 18),
            tags="overlay"
        )
        
        self.canvas.create_text(
            400, 400,
            text="Press R to Restart",
            fill='#ffff00',
            font=('Courier', 14),
            tags="overlay"
        )
    
    def show_win(self):
        """Tampilkan layar menang"""
        self.canvas.create_rectangle(
            200, 250, 600, 450,
            fill='#000000',
            outline='#00ff00',
            width=3,
            tags="overlay"
        )
        
        self.canvas.create_text(
            400, 300,
            text="VICTORY!",
            fill='#00ff00',
            font=('Courier', 36, 'bold'),
            tags="overlay"
        )
        
        self.canvas.create_text(
            400, 350,
            text=f"You reached {self.jarak} KM!",
            fill='#ffffff',
            font=('Courier', 18),
            tags="overlay"
        )
        
        self.canvas.create_text(
            400, 400,
            text="Press R to Play Again",
            fill='#ffff00',
            font=('Courier', 14),
            tags="overlay"
        )
    
    def update_game(self):
        """Update game logic"""
        if not self.game_over and not self.menang and not self.paused:
            # Animasi garis jalan
            for line in self.lines:
                self.canvas.move(line, 0, self.kecepatan)
                coords = self.canvas.coords(line)
                if coords and coords[1] > 700:
                    self.canvas.coords(line, 390, -30, 410, 0)
            
            # Gerakkan musuh
            self.enemy1_pos = self.move_enemy(self.enemy1_parts, self.enemy1_pos, self.kecepatan)
            self.enemy2_pos = self.move_enemy(self.enemy2_parts, self.enemy2_pos, self.kecepatan)
            
            # Respawn enemy 1
            if self.enemy1_pos[1] > 700:
                new_x = random.choice(self.jalur)
                self.enemy1_pos = [new_x, -100]
                for i, part in enumerate(self.enemy1_parts):
                    self.canvas.coords(part, new_x, -100 + (i*0), new_x+45, -55 + (i*0))
                self.jarak += 1
            
            # Respawn enemy 2
            if self.enemy2_pos[1] > 700:
                new_x = random.choice([x for x in self.jalur if x != self.enemy1_pos[0]])
                self.enemy2_pos = [new_x, -350]
                for i, part in enumerate(self.enemy2_parts):
                    self.canvas.coords(part, new_x, -350 + (i*0), new_x+45, -305 + (i*0))
                self.jarak += 1
            
            # Update kecepatan
            self.kecepatan = min(3 + (self.jarak // 8), 12)
            
            # Update UI
            self.canvas.itemconfig(self.score_text, text=f"DISTANCE: {self.jarak} KM")
            self.canvas.itemconfig(self.speed_text, text=f"SPEED: {self.kecepatan}")
            
            # Efek kecepatan (ubah warna speed)
            if self.kecepatan > 8:
                self.canvas.itemconfig(self.speed_text, fill='#ff0000')
            else:
                self.canvas.itemconfig(self.speed_text, fill=self.colors['speed'])
            
            # Cek tabrakan
            if self.check_collision(self.player_parts, self.enemy1_parts) or \
               self.check_collision(self.player_parts, self.enemy2_parts):
                self.game_over = True
                self.show_game_over()
            
            # Cek kemenangan
            if self.jarak >= 100:
                self.menang = True
                self.show_win()
        
        self.root.after(50, self.update_game)
    
    def key_press(self, event):
        """Handle keyboard press"""
        key = event.keysym.lower()
        
        if key == 'p' and not self.game_over and not self.menang:
            self.paused = not self.paused
            if self.paused:
                self.canvas.create_text(400, 350, text="PAUSED", 
                                       fill='#ffff00', font=('Courier', 36, 'bold'),
                                       tags="pause")
            else:
                self.canvas.delete("pause")
        
        if self.game_over or self.menang:
            if key == 'r':
                self.restart_game()
            return
        
        if not self.paused:
            if key in ['left', 'a']:
                self.move_left = True
            elif key in ['right', 'd']:
                self.move_right = True
            elif key in ['up', 'w']:
                self.move_up = True
            elif key in ['down', 's']:
                self.move_down = True
    
    def key_release(self, event):
        """Handle keyboard release"""
        key = event.keysym.lower()
        
        if key in ['left', 'a']:
            self.move_left = False
        elif key in ['right', 'd']:
            self.move_right = False
        elif key in ['up', 'w']:
            self.move_up = False
        elif key in ['down', 's']:
            self.move_down = False
    
    def restart_game(self):
        """Restart game"""
        # Reset variabel
        self.jarak = 0
        self.kecepatan = 3
        self.game_over = False
        self.menang = False
        self.paused = False
        
        # Hapus overlay
        self.canvas.delete("overlay")
        self.canvas.delete("pause")
        
        # Reset posisi player
        self.move_player(-(self.player_pos[0] - 350), -(self.player_pos[1] - 580))
        
        # Reset enemy positions
        new_x1 = random.choice(self.jalur)
        new_x2 = random.choice([x for x in self.jalur if x != new_x1])
        
        self.enemy1_pos = [new_x1, -100]
        self.enemy2_pos = [new_x2, -350]
        
        for i, part in enumerate(self.enemy1_parts):
            self.canvas.coords(part, new_x1, -100 + (i*0), new_x1+45, -55 + (i*0))
        for i, part in enumerate(self.enemy2_parts):
            self.canvas.coords(part, new_x2, -350 + (i*0), new_x2+45, -305 + (i*0))
    
    def bind_controls(self):
        """Bind keyboard controls"""
        self.root.bind('<KeyPress>', self.key_press)
        self.root.bind('<KeyRelease>', self.key_release)

# Jalankan game
if __name__ == "__main__":
    root = Tk()
    game = DodgingGame(root)
    root.mainloop()