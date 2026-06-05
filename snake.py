import pygame
import math

class Snake:
    def __init__(self, grid_width, grid_height, grid_size=30):
        self.grid_width = grid_width
        self.grid_height = grid_height
        self.grid_size = grid_size
        self.reset()

    def reset(self):
        # Start in the middle of the grid, heading right
        mid_x = self.grid_width // 4
        mid_y = self.grid_height // 2
        self.body = [
            [mid_x, mid_y],
            [mid_x - 1, mid_y],
            [mid_x - 2, mid_y]
        ]
        self.direction = (1, 0)  # Right
        self.next_direction = (1, 0)
        self.glow_phase = 0

    def change_direction(self, new_dir):
        # Prevent moving directly backwards into self
        if (new_dir[0] * -1, new_dir[1] * -1) != self.direction:
            self.next_direction = new_dir

    def move(self, grow=False):
        self.direction = self.next_direction
        
        # Calculate new head position
        head = self.body[0]
        new_head = [head[0] + self.direction[0], head[1] + self.direction[1]]
        
        # Add new head
        self.body.insert(0, new_head)
        
        # If not growing, remove tail
        if not grow:
            self.body.pop()

    def check_collision(self):
        head = self.body[0]
        
        # Wall collisions
        if head[0] < 0 or head[0] >= self.grid_width or head[1] < 0 or head[1] >= self.grid_height:
            return True
            
        # Self collision (skip checking collision with head itself)
        if head in self.body[1:]:
            return True
            
        return False

    def draw(self, surface):
        self.glow_phase += 0.1
        pulse = (math.sin(self.glow_phase) + 1) / 2  # Range 0 to 1
        
        # Base colors (Neon Green/Cyan theme)
        glow_color = (0, 255, 127)  # Spring green
        core_color = (200, 255, 230)
        eye_color = (0, 0, 0)
        
        # 1. Draw Glow Effect
        # To draw glow in Pygame, we can create a transparent surface or draw scaled layers
        for index, segment in enumerate(self.body):
            # Calculate pixel coordinates
            px = segment[0] * self.grid_size
            py = segment[1] * self.grid_size
            
            # Glow expands/contracts slightly
            glow_radius = int(self.grid_size * 0.7 + pulse * 2)
            
            # Sub-surface for alpha blending
            glow_surf = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
            
            # Draw gradient circles on the sub-surface
            # Outer glow
            alpha = int(40 - (30 * (index / len(self.body)))) # Fade out along tail
            if alpha < 10:
                alpha = 10
            
            pygame.draw.circle(glow_surf, glow_color + (alpha,), (glow_radius, glow_radius), glow_radius)
            pygame.draw.circle(glow_surf, glow_color + (alpha + 30,), (glow_radius, glow_radius), int(glow_radius * 0.7))
            
            # Blit centered on segment position
            surface.blit(glow_surf, (px + self.grid_size // 2 - glow_radius, py + self.grid_size // 2 - glow_radius))

        # 2. Draw Solid Body segments
        for index, segment in enumerate(self.body):
            px = segment[0] * self.grid_size
            py = segment[1] * self.grid_size
            
            # Draw segment block (slightly rounded or centered)
            # Head is slightly larger/different shape than tail segments
            if index == 0:
                # Head
                head_rect = pygame.Rect(px + 2, py + 2, self.grid_size - 4, self.grid_size - 4)
                pygame.draw.rect(surface, glow_color, head_rect, border_radius=8)
                pygame.draw.rect(surface, core_color, pygame.Rect(px + 5, py + 5, self.grid_size - 10, self.grid_size - 10), border_radius=4)
                
                # Draw Eyes
                eye_size = 4
                offset = 6
                # Position eyes based on direction
                dx, dy = self.direction
                if dx == 1 or dx == -1: # Moving horizontal
                    # Left eye, Right eye relative to direction
                    e1_y = py + offset
                    e2_y = py + self.grid_size - offset - eye_size
                    e_x = px + (self.grid_size - offset if dx == 1 else offset)
                    pygame.draw.rect(surface, eye_color, pygame.Rect(e_x, e1_y, eye_size, eye_size))
                    pygame.draw.rect(surface, eye_color, pygame.Rect(e_x, e2_y, eye_size, eye_size))
                elif dy == 1 or dy == -1: # Moving vertical
                    e1_x = px + offset
                    e2_x = px + self.grid_size - offset - eye_size
                    e_y = py + (self.grid_size - offset if dy == 1 else offset)
                    pygame.draw.rect(surface, eye_color, pygame.Rect(e1_x, e_y, eye_size, eye_size))
                    pygame.draw.rect(surface, eye_color, pygame.Rect(e2_x, e_y, eye_size, eye_size))
            else:
                # Body/Tail segments get progressively smaller
                shrink = min(index * 0.5, self.grid_size * 0.3)
                seg_w = self.grid_size - 4 - shrink
                offset = 2 + shrink / 2
                
                seg_rect = pygame.Rect(px + offset, py + offset, seg_w, seg_w)
                
                # Interpolate body color from neon green to dark green along the tail
                t = index / len(self.body)
                seg_color = (
                    int(glow_color[0] * (1 - t) + 0 * t),
                    int(glow_color[1] * (1 - t) + 128 * t),
                    int(glow_color[2] * (1 - t) + 55 * t)
                )
                
                pygame.draw.rect(surface, seg_color, seg_rect, border_radius=int(6 - shrink*0.1))
