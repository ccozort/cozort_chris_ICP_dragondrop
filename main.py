# This file was created by: Chris Cozort
# Content inspired by: Chris Bradfield
# I do solemnly swear to create concise and informative comments

'''
The game engine consists of three (four) basic components:
Input - keys, buttons, voice, mouse, touch, breath, movement, control stick
Process - input processed (direction of control, magnitude)
Output - Draw new frames pixels, sound, haptics (senses)
(Store)
change test


GOALS: Collect Dragon Eggs 
RULES: Have to do it in a certain amount of time
FEEDBACK: 
FREEDOM: 
'''

import pygame as pg
from os import path
from settings import *  
from sprites import *
from utils import *
import sys


vec = pg.math.Vector2

# the game class a blueprint for the whole game...
class Game:
    def __init__(self):
        pg.init()
        pg.mixer.init()
        self.screen = pg.display.set_mode((WIDTH, HEIGHT))
        print('game class initialized')
        self.clock = pg.time.Clock()
        self.score = 0
        self.highscore = 0
    def load_data(self, map):
        self.game_dir = path.dirname(__file__)
        self.game_save_file = path.join(self.game_dir,"highscore.txt")
        self.img_dir = path.join(self.game_dir, 'images')
        self.terrain_img = path.join(self.img_dir, 'terrain.png')
        ################# sound handling ####################
        self.snd_dir = path.join(self.game_dir, 'sounds')
        self.pickup_snd = pg.mixer.Sound(path.join(self.snd_dir, "coin_pickup.mp3"))

        self.map = Map(path.join(self.game_dir, map))
        print(self.map)
        # want to see if file exists and create if not
        try:
            with open(self.game_save_file, 'x', encoding="utf-8") as file:
                file.write("Hello, World!")
            print("File created successfully.")
        except FileExistsError:
            print("File already exists. No action taken.")

        # open file and try to set high score with except set high score to zero
        with open(self.game_save_file, 'r') as f:
            try:
                self.highscore = int(f.read())
                print('high score set')
            except:
                self.highscore = 0
                print("high score is zero")
    
    def next_level(self, level):
        self.load_data(level)

        for row, tiles in enumerate(self.map.data):
                    for col, tile in enumerate(tiles):
                        if tile == 1:
                            Wall(self, col, row)
                            print(col,row)
                        if tile == 'M':
                            Mob(self, vec(col, row))
                        if tile == 'C':
                            Coin(self, col, row)
                        if tile == 'I':
                            f = FloorTile(self, col, row, CYAN)
                            f.variant = "ice"

    def new(self):
        self.load_data('level1.txt')
        self.all_sprites = pg.sprite.LayeredUpdates()
        self.all_walls = pg.sprite.LayeredUpdates()
        self.all_mobs = pg.sprite.LayeredUpdates()
        self.all_coins = pg.sprite.LayeredUpdates()
        self.all_particles = pg.sprite.LayeredUpdates()
        self.all_tiles = pg.sprite.LayeredUpdates()
        self.all_pews = pg.sprite.LayeredUpdates()
        # instantiate player sswwwwhere
        
        print(self.map.data)
        for row, tiles in enumerate(self.map.data):
            for col, tile in enumerate(tiles):
                if tile == 1:
                    
                    Wall(self, col, row)
                    print(col,row)
                if tile == 'M':
                    Mob(self, vec(col, row))
                if tile == 'C':
                    Coin(self, col, row)
                if tile == 'I':
                    f = FloorTile(self, col, row, CYAN)
                    f.variant = "ice"
                    
        # for row, tiles in enumerate(self.map.data):
        #     for col, tile in enumerate(tiles):
        #         if tile == 'P':
        #             self.player = Player(self, col, row)
        self.player = Player(self, 2, 2)
        Mob(self, vec(5, 5))
        Wall(self, 5, 5)


        
        # pg.mixer.music.load(path.join(self.snd_dir, "background_music.ogg"))
        # pg.mixer.music.play(loops=-1)
    def run(self):
        self.playing = True
        while self.playing:
            # sets the delta time property and runs the tick function at FPS/1000
            self.dt = self.clock.tick(FPS) / 1000
            self.events() # this gets player input
            self.update() # this updates the game
            self.draw() # this draws sprites
    def events(self):
        for event in pg.event.get():
            if event.type == pg.QUIT:
                if self.score > self.highscore:
                    with open(path.join(self.game_dir, self.game_save_file), 'w') as f:
                        f.write(str(self.score))
                if self.playing:
                    self.playing = False
                self.running = False
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_SPACE:
                    g.playing = False
    # this block of code handles processing of changes based on input
    def update(self):
        if self.player.coins > 2:
            self.player.coins = 0
            self.next_level("level2.txt")
        self.all_sprites.update()
    # draw text on screen anywhere 
    def draw_text(self, text, size, color, x, y):
        font_name = pg.font.match_font('arial')
        # instantiate the Font class
        font = pg.font.Font(font_name, size)
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect()
        text_rect.midtop = (x,y)
        self.screen.blit(text_surface, text_rect)
    def draw(self):
        self.screen.fill(BLUE)
        self.all_sprites.draw(self.screen)
        self.draw_text("Frames per second: " + str(floor(1/self.dt) ), 24, WHITE, WIDTH/2, HEIGHT/4)
        self.draw_text(f"Coins:{self.player.coins} ", 24, WHITE, WIDTH/2, HEIGHT/9)
        self.draw_text(f"High Score:{self.highscore} ", 24, WHITE, WIDTH/2, HEIGHT/11)
        pg.display.flip()
    
    def show_start_screen(self):
        # add music for start screen here...
        self.screen.fill(BLACK)
        self.draw_text("THE BEST GAME EVAH!", 48, WHITE, WIDTH/2, HEIGHT/2)
        pg.display.flip()
        self.wait_for_key()

    def show_go_screen(self):
        self.screen.fill(BLACK)
        self.draw_text("GAME OVER", 100, RED, WIDTH / 2, HEIGHT / 2)
        self.draw_text("Press a key to start", 75, WHITE, WIDTH / 2, HEIGHT * 3 / 4)
        pg.display.flip()
        self.wait_for_key()

    def wait_for_key(self):
        pg.event.wait()
        waiting = True
        while waiting:
            self.clock.tick(FPS)
            for event in pg.event.get():
                if event.type == pg.QUIT:
                    waiting = False
                    self.quit()
                if event.type == pg.KEYUP:
                    waiting = False
    
    def quit(self):
        pg.quit()
        # sys.exit()

if __name__ == "__main__":
    g = Game()

g.show_start_screen()

while True:
    g.new()
    g.run()
    g.show_go_screen()
  
