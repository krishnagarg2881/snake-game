import random
import pygame
import math

class Food:
    def __init__(self, grid_width, grid_height, grid_size=30):
        self.grid_width = grid_width
        self.grid_height = grid_height
        self.grid_size = grid_size
        self.position = [0, 0]
        self.color = (255, 40, 80)      # Neon red/pink
        self.glow_color = (255, 0, 100)
        self.glow_phase = 0

    def spawn(self, snake_body):
        while True:
            self.position = [
                random.randint(0, self.grid_width - 1),
                random.randint(0, self.grid_height - 1)
            ]
            if self.position not in snake_body:
                break

    def draw(self, surface):
        self.glow_phase += 0.15
        pulse = (math.sin(self.glow_phase) + 1) / 2 # 0 to 1
        
        # Pixel coordinates
        px = self.position[0] * self.grid_size
        py = self.position[1] * self.grid_size
        cx = px + self.grid_size // 2
        cy = py + self.grid_size // 2
        
        # 1. Glow Effect (Transparent layer)
        glow_radius = int(self.grid_size * 0.6 + pulse * 4)
        glow_surf = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
        
        # Soft outer glow
        alpha = int(60 + pulse * 20)
        pygame.draw.circle(glow_surf, self.glow_color + (alpha,), (glow_radius, glow_radius), glow_radius)
        pygame.draw.circle(glow_surf, self.glow_color + (alpha + 40,), (glow_radius, glow_radius), int(glow_radius * 0.6))
        
        surface.blit(glow_surf, (cx - glow_radius, cy - glow_radius))
        
        # 2. Main Apple Body
        radius = int(self.grid_size * 0.35)
        pygame.draw.circle(surface, self.color, (cx, cy), radius)
        
        # Shiny highlighted core
        pygame.draw.circle(surface, (255, 200, 210), (cx - 2, cy - 2), int(radius * 0.4))
        
        # Small green leaf
        leaf_rect = pygame.Rect(cx, cy - radius - 2, 3, 4)
        pygame.draw.ellipse(surface, (50, 220, 50), leaf_rect)


class GoldenFood:
    def __init__(self, grid_width, grid_height, grid_size=30, duration_seconds=7):
        self.grid_width = grid_width
        self.grid_height = grid_height
        self.grid_size = grid_size
        self.position = [0, 0]
        self.color = (255, 215, 0)       # Golden Gold
        self.glow_color = (255, 165, 0)  # Golden Orange
        self.glow_phase = 0
        
        # Timers
        self.duration_frames = duration_seconds * 60  # Will be adjusted by fps in game loop
        self.remaining_frames = 0
        self.is_active = False

    def spawn(self, snake_body, fps):
        while True:
            self.position = [
                random.randint(0, self.grid_width - 1),
                random.randint(0, self.grid_height - 1)
            ]
            if self.position not in snake_body:
                break
        self.remaining_frames = self.duration_frames
        self.is_active = True

    def update(self):
        if self.is_active:
            self.remaining_frames -= 1
            if self.remaining_frames <= 0:
                self.is_active = False

    def draw(self, surface):
        if not self.is_active:
            return
            
        self.glow_phase += 0.25
        pulse = (math.sin(self.glow_phase) + 1) / 2
        
        # Flashing alert if time is running out (less than 2.5 seconds remaining)
        is_flashing = self.remaining_frames < 150
        if is_flashing and (self.remaining_frames // 8) % 2 == 0:
            return # Skip drawing this frame to flash
            
        # Pixel coordinates
        px = self.position[0] * self.grid_size
        py = self.position[1] * self.grid_size
        cx = px + self.grid_size // 2
        cy = py + self.grid_size // 2
        
        # 1. Glow Effect
        glow_radius = int(self.grid_size * 0.75 + pulse * 5)
        glow_surf = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
        
        alpha = int(70 + pulse * 30)
        pygame.draw.circle(glow_surf, self.glow_color + (alpha,), (glow_radius, glow_radius), glow_radius)
        pygame.draw.circle(glow_surf, (255, 255, 200, alpha + 60), (glow_radius, glow_radius), int(glow_radius * 0.55))
        
        surface.blit(glow_surf, (cx - glow_radius, cy - glow_radius))
        
        # 2. Main Star/Golden Jewel Shape
        radius = int(self.grid_size * 0.38)
        # Draw diamond/star shape
        points = [
            (cx, cy - radius),               # Top
            (cx + radius * 0.7, cy - radius * 0.3),
            (cx + radius, cy),               # Right
            (cx + radius * 0.7, cy + radius * 0.3),
            (cx, cy + radius),               # Bottom
            (cx - radius * 0.7, cy + radius * 0.3),
            (cx - radius, cy),               # Left
            (cx - radius * 0.7, cy - radius * 0.3),
        ]
        pygame.draw.polygon(surface, self.color, points)
        pygame.draw.polygon(surface, (255, 255, 230), [
            (cx, cy - radius * 0.5),
            (cx + radius * 0.3, cy),
            (cx, cy + radius * 0.5),
            (cx - radius * 0.3, cy)
        ])


class Particle:
    def __init__(self, x, y, vx, vy, color, size, lifetime):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.size = size
        self.max_lifetime = lifetime
        self.lifetime = lifetime

    def update(self):
        self.x += self.vx
        self.y += self.vy
        # Slow down slightly (friction)
        self.vx *= 0.95
        self.vy *= 0.95
        self.lifetime -= 1

    def draw(self, surface):
        if self.lifetime <= 0:
            return
            
        alpha = int((self.lifetime / self.max_lifetime) * 255)
        radius = int(max(1, self.size * (self.lifetime / self.max_lifetime)))
        
        # Create a tiny transparent surface for smooth alpha blending
        part_surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(part_surf, self.color + (alpha,), (radius, radius), radius)
        surface.blit(part_surf, (int(self.x) - radius, int(self.y) - radius))


class ParticleSystem:
    def __init__(self):
        self.particles = []

    def spawn_burst(self, cx, cy, color, count=15):
        for _ in range(count):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(1.5, 4.5)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            
            size = random.uniform(3, 6)
            lifetime = random.randint(20, 40)
            
            self.particles.append(Particle(cx, cy, vx, vy, color, size, lifetime))

    def update(self):
        for particle in self.particles:
            particle.update()
        # Filter out dead particles
        self.particles = [p for p in self.particles if p.lifetime > 0]

    def draw(self, surface):
        for particle in self.particles:
            particle.draw(surface)
