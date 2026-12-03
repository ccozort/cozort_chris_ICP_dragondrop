import pygame as pg
from pygame.sprite import Sprite
from settings import *
from utils import *
from os import path
from math import *

from random import randint
from random import choice

vec = pg.math.Vector2

# create player class with Sprite as super Class

def collide_hit_rect(one, two):
    return one.hit_rect.colliderect(two.rect)

# this function checks for x and y collision in sequence and sets the position based on collision direction
def collide_with_walls(sprite, group, dir):
    if dir == 'x':
        hits = pg.sprite.spritecollide(sprite, group, False, collide_hit_rect)
        if hits:
            # print("collided with wall from x dir")
            if sprite.vel.x > 0:
                sprite.pos.x = hits[0].rect.left - sprite.hit_rect.width / 2
            if sprite.vel.x < 0:
                sprite.pos.x = hits[0].rect.right + sprite.hit_rect.width / 2
            sprite.vel.x = 0
            sprite.hit_rect.centerx = sprite.pos.x
    if dir == 'y':
        hits = pg.sprite.spritecollide(sprite, group, False, collide_hit_rect)
        if hits:
            # print("collided with wall from y dir")
            if sprite.vel.y > 0:
                sprite.pos.y = hits[0].rect.top - sprite.hit_rect.height / 2
            if sprite.vel.y < 0:
                sprite.pos.y = hits[0].rect.bottom + sprite.hit_rect.height / 2
            sprite.vel.y = 0
            sprite.hit_rect.centery = sprite.pos.y

class Player(Sprite):
    def __init__(self, game, x, y):
        self._layer = 1
        self.groups = game.all_sprites
        Sprite.__init__(self, self.groups)
        self.game = game
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "sprite_sheet.png"))
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image = self.spritesheet.get_image(0,0,TILESIZE *2, TILESIZE*2)
        self.image.set_colorkey(BLACK)
        self.rect = self.image.get_rect()
        # player motion attributes
        self.vel = vec(0,0)
        self.acc = vec(0,0)
        self.pos = vec(x,y) * TILESIZE
        self.cofric = PLAYER_FRIC
        self.hit_rect = PLAYER_HIT_RECT
        self.current_frame = 0
        self.last_update = 0
        self.jumping = False
        self.moving = False
        self.coins = 0
        self.grid = []

        print("player instance created")
        self.load_images()
    # gets player input
    def get_keys(self):
        keys = pg.key.get_pressed()
        if keys[pg.K_a]:
            self.acc.x = -PLAYER_ACC
        if keys[pg.K_d]:
            self.acc.x = PLAYER_ACC
        if keys[pg.K_w]:
            self.acc.y = -PLAYER_ACC
        if keys[pg.K_s]:
            self.acc.y = PLAYER_ACC
        if keys[pg.K_f]:
            self.pew()
         
        # # unsure if this code is needed
        # if self.vel.x != 0 and self.vel.y != 0:
        #     self.vel *= 0.7071
    

    def pew(self):
        mpos = pg.mouse.get_pos()
        print(mpos)
        targetx = mpos[0]
        targety = mpos[1]
        dx = targetx - self.hit_rect.x
        dy = targety - self.hit_rect.y
        angle = atan2(dx, dy)
        speed_x = 10 * sin(angle)
        speed_y = 10 * cos(angle)
        
        PewPew(self.game, self.pos.x, self.pos.y, TILESIZE/4, TILESIZE/4, speed_x, speed_y)
    def jump(self):
        pass
    def load_images(self):
        self.idle_frames = [self.spritesheet.get_image(0,0, TILESIZE,TILESIZE), self.spritesheet.get_image(32,0, TILESIZE*2,TILESIZE*2)]
    def animate(self):
        now = pg.time.get_ticks()
        if not self.jumping and not self.moving:
            # this determines when to display the next frame
            if now - self.last_update > 350:
                self.last_update = now
                self.current_frame = (self.current_frame + 1) % len(self.idle_frames)
                bottom = self.rect.bottom
                self.image = self.idle_frames[self.current_frame]
                self.rect = self.image.get_rect()
                self.rect.bottom = bottom
        elif self.moving:
            if now - self.last_update > 350:
                self.last_update = now
                self.current_frame = (self.current_frame + 1) % len(self.moving_frames)
                bottom = self.rect.bottom
                self.image = self.moving_frames[self.current_frame]
                self.rect = self.image.get_rect()
                self.rect.bottom = bottom

    def update(self):
        self.animate()
        self.acc = vec(0,0)
        self.get_keys()
        self.acc.x += self.vel.x * self.cofric
        self.acc.y += self.vel.y * self.cofric
        self.vel += self.acc
        if abs(self.vel.x) < 0.1:
            self.vel.x = 0
        if abs(self.vel.y) < 0.1:
            self.vel.y = 0
        # self.pos += self.vel * self.game.dt + 0.5 * self.acc * (self.game.dt ** 2)
        # self.pos += self.vel * self.game.dt + 0.5 * self.acc
        self.pos += self.vel + 0.5 * self.acc
        tile_hits = pg.sprite.spritecollide(self, self.game.all_tiles, False)
        if tile_hits:
            if tile_hits[0].variant == "ice":
                # print("i hit some ice...")
                self.cofric = 0
        else:
            # print("i'm not hitting ice")
            self.cofric = -.1
            # print(self.cofric)
        hits = pg.sprite.spritecollide(self, self.game.all_coins, False)
        if hits:
            self.game.next_level('level2.txt')
            self.coins += 1
            self.game.score += 1
            self.game.pickup_snd.play()
            # print(f"I have {self.coins} coins")
            for i in range(100):
                Particle(self.game, hits[0].rect.x, hits[0].rect.y)
                hits[0].kill()
            # print(str(len(self.game.all_particles)))
        self.hit_rect.centerx = self.pos.x
        collide_with_walls(self, self.game.all_walls, 'x')
        self.hit_rect.centery = self.pos.y
        collide_with_walls(self, self.game.all_walls, 'y')
        self.rect.center = self.hit_rect.center

class PewPew(Sprite):
    def __init__(self, game, x, y, w, h, sx, sy):
        self.groups = game.all_sprites, game.all_pews
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((w,h))
        self.image.set_colorkey(BLACK)
        self.rect = self.image.get_rect()
        self.radius = TILESIZE/4
        pg.draw.circle(self.image, YELLOW, self.rect.center, self.radius)
        self.rect.x = x
        self.rect.y = y
        self.speed_x = sx
        self.speed_y = sy
        self.fired = False
    def update(self):
        self.rect.x += self.speed_x
        self.rect.y += self.speed_y
        if self.rect.y < 0 or self.rect.y > HEIGHT:
            self.kill()

class Mob(Sprite):
    # def __init__(self, game, x, y):
    def __init__(self, game, grid_pos):
        self.groups = game.all_sprites, game.all_mobs
        Sprite.__init__(self, self.groups)
        self.game = game
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "sprite_sheet.png"))
        self.image = self.spritesheet.get_image(64,0,TILESIZE, TILESIZE)
        self.image.set_colorkey(BLACK)
        
        # self.rect.x = x
        # self.rect.y = y
        self.speed = 3
        self.vel = vec(0,0)
        # self.pos = vec(x,y) * TILESIZE
        self.pos = get_pixel_center(grid_pos)
        self.rect = self.image.get_rect(center=self.pos)
        self.hit_rect = MOB_HIT_RECT
        self.current_frame = 0
        self.last_update = 0
        self.jumping = False
        self.moving = False
        self.path = []
        print("player instance created")
        self.load_images()
    def load_images(self):
            self.idle_frames = [self.spritesheet.get_image(64,0, TILESIZE,TILESIZE), self.spritesheet.get_image(96,0, TILESIZE,TILESIZE)]
    def animate(self):
            now = pg.time.get_ticks()
            if not self.jumping and not self.moving:
                # this determines when to display the next frame
                if now - self.last_update > 350:
                    self.last_update = now
                    self.current_frame = (self.current_frame + 1) % len(self.idle_frames)
                    bottom = self.rect.bottom
                    self.image = self.idle_frames[self.current_frame]
                    self.rect = self.image.get_rect()
                    self.rect.bottom = bottom
            elif self.moving:
                if now - self.last_update > 350:
                    self.last_update = now
                    self.current_frame = (self.current_frame + 1) % len(self.moving_frames)
                    bottom = self.rect.bottom
                    self.image = self.moving_frames[self.current_frame]
                    self.rect = self.image.get_rect()
                    self.rect.bottom = bottom
    
    def follow(self, obj):
        # make the player follow the given object
        direction = vec(obj.rect.centerx - self.rect.centerx, obj.rect.centery - self.rect.centery)
        if direction.length() > 0:
            direction = direction.normalize()
        self.vel = direction

    def get_path(self):
        self.current_player_grid = get_grid_pos(self.game.player.rect.center)
        # print(current_player_grid)
        self.current_mob_grid = get_grid_pos(self.rect.center)
        # print(current_enemy_grid)
        self.path = bfs_path(self.game.map.data, self.current_mob_grid, self.current_player_grid)
        # print(self.path)

    
    def bfs_follow(self):
        # print("trying to follow")
        # print(self.path)
        if not self.path:
            print('no path')
            return
            # Target the center of the next tile in the path
        target_pixel = get_pixel_center(self.path[0])
        print("target")
        print(target_pixel)
        direction = target_pixel - self.pos
        distance = direction.length()

        if distance <= self.speed:
            # Snap to waypoint and pop it so we move to the next one
            self.pos = target_pixel
            self.path.pop(0)
        else:
            # Normalize vector and move smoothly toward waypoint
            self.pos += direction.normalize() * self.speed

        self.rect.center = (round(self.pos.x), round(self.pos.y))
    
    def update(self):
        self.animate()
        
        self.get_path()

        self.bfs_follow()
        # print(self.pos)
        
        # # self.follow(self.game.player)
        # self.pos += self.vel * self.speed
        # self.hit_rect.centerx = self.pos.x
        # collide_with_walls(self, self.game.all_walls, 'x')
        # self.hit_rect.centery = self.pos.y
        # collide_with_walls(self, self.game.all_walls, 'y')
        # # self.hit_rect.centerx = self.pos.x
        # # collide_with_walls(self, self.game.all_mobs, 'x')
        # # self.hit_rect.centery = self.pos.y
        # # collide_with_walls(self, self.game.all_mobs, 'y')
        # self.rect.center = self.hit_rect.center

class Particle(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_particles
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE/4, TILESIZE/4))
        self.image.fill(GREEN)
        self.rect = self.image.get_rect()
        self.vel = vec(randint(-180,180),randint(-180,180)) 
        self.pos = vec(x,y)
        self.speed = 2
        self.rect.center = self.pos
        self.countdown = Cooldown()
        self.countdown.event_time = floor(pg.time.get_ticks()/1000)
        # print("I created a particle")
        # print(self.rect.x)
        # print(self.rect.y)
    def get_variant(self):
        return 
        pass
    def update(self):
        self.countdown.ticking()
        self.pos += self.vel * self.speed * self.game.dt
        if self.countdown.delta > 1:
            self.kill()
            # print(str(len(self.game.all_particles)))
        self.rect.x = self.pos.x
        self.rect.y = self.pos.y
        
class Wall(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_walls
        self._layer = 1
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image.fill(GREEN)
        self.spritesheet = Spritesheet(self.game.terrain_img)
        self.image = self.spritesheet.get_image(choice([1,2,3])*TILESIZE,0,TILESIZE, TILESIZE)
        # self.image.set_colorkey(BLACK)
        self.rect = self.image.get_rect()
        self.vel = vec(0,0) 
        self.pos = vec(x,y) * TILESIZE
        self.rect.center = self.pos

class FloorTile(Sprite):
    def __init__(self, game, x, y, color):
        self.groups = game.all_sprites, game.all_tiles
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image.fill(color)
        self.rect = self.image.get_rect()
        self.vel = vec(0,0) 
        self.pos = vec(x,y) * TILESIZE
        self.rect.center = self.pos
        self.variant = ""

    # new object type Wall that is green
class Coin(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_coins
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE, TILESIZE))
        
        # pg.draw.ellipse(self.image, GOLD, (TILESIZE//2, TILESIZE//2), TILESIZE//2)
        self.image.set_colorkey(BLACK)
        self.image.fill(GOLD)
        self.rect = self.image.get_rect()
        self.vel = vec(0,0) 
        self.pos = vec(x,y) * TILESIZE
        self.rect.center = self.pos

    # new object type Wall that is green
