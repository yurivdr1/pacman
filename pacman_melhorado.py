import random
import json
import os
import time
from enum import Enum

# Configurações do Jogo
GRID_WIDTH = 40
GRID_HEIGHT = 20
RECORD_FILE = "record.json"

# Direções
class Direction(Enum):
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)
    NONE = (0, 0)

class PacMan:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.direction = Direction.NONE
        self.next_direction = Direction.NONE
        
    def update(self, maze):
        # Tenta se mover na direção desejada primeiro
        next_x = self.x + self.next_direction.value[0]
        next_y = self.y + self.next_direction.value[1]
        
        if self._is_valid_move(next_x, next_y, maze):
            self.direction = self.next_direction
        
        # Move na direção atual
        next_x = self.x + self.direction.value[0]
        next_y = self.y + self.direction.value[1]
        
        if self._is_valid_move(next_x, next_y, maze):
            self.x = next_x
            self.y = next_y
    
    def _is_valid_move(self, x, y, maze):
        if x < 0 or x >= len(maze[0]) or y < 0 or y >= len(maze):
            return False
        return maze[y][x] != 1
    
    def get_position(self):
        return (self.x, self.y)

class Ghost:
    def __init__(self, x, y, symbol, speed=2):
        self.x = x
        self.y = y
        self.symbol = symbol
        self.speed = speed
        self.move_counter = 0
        self.direction = random.choice(list(Direction)[:-1])
        
    def update(self, maze, pacman_pos):
        self.move_counter += 1
        if self.move_counter >= self.speed:
            self.move_counter = 0
            self._move(maze, pacman_pos)
    
    def _move(self, maze, pacman_pos):
        if random.random() < 0.1:
            self.direction = random.choice(list(Direction)[:-1])
        
        next_x = self.x + self.direction.value[0]
        next_y = self.y + self.direction.value[1]
        
        if not self._is_valid_move(next_x, next_y, maze):
            self.direction = random.choice(list(Direction)[:-1])
            next_x = self.x + self.direction.value[0]
            next_y = self.y + self.direction.value[1]
        
        if self._is_valid_move(next_x, next_y, maze):
            self.x = next_x
            self.y = next_y
    
    def _is_valid_move(self, x, y, maze):
        if x < 0 or x >= len(maze[0]) or y < 0 or y >= len(maze):
            return False
        return maze[y][x] != 1
    
    def get_position(self):
        return (self.x, self.y)

class Game:
    def __init__(self):
        self.maze = self._create_maze()
        self.pellets = self._create_pellets()
        self.pacman = PacMan(5, 5)
        self.ghosts = [
            Ghost(15, 10, 'R', speed=3),
            Ghost(18, 10, 'P', speed=3),
            Ghost(15, 12, 'C', speed=2),
            Ghost(18, 12, 'O', speed=2),
        ]
        
        self.score = 0
        self.lives = 3
        self.game_over = False
        self.win = False
        self.record = self._load_record()
        self.pellet_points = 10
        self.move_count = 0
        self.game_state = "playing"  # playing, game_over, win
        
    def _create_maze(self):
        maze = [[0 for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
        
        # Bordas
        for x in range(GRID_WIDTH):
            maze[0][x] = 1
            maze[GRID_HEIGHT-1][x] = 1
        for y in range(GRID_HEIGHT):
            maze[y][0] = 1
            maze[y][GRID_WIDTH-1] = 1
        
        # Paredes internas
        for y in range(4, GRID_HEIGHT-3, 6):
            for x in range(3, GRID_WIDTH-3, 8):
                for dy in range(3):
                    for dx in range(4):
                        if y+dy < GRID_HEIGHT and x+dx < GRID_WIDTH:
                            maze[y+dy][x+dx] = 1
        
        return maze
    
    def _create_pellets(self):
        pellets = set()
        for y in range(len(self.maze)):
            for x in range(len(self.maze[0])):
                if self.maze[y][x] == 0:
                    if (x, y) not in [(5, 5), (15, 10), (18, 10), (15, 12), (18, 12)]:
                        if random.random() < 0.6:
                            pellets.add((x, y))
        return pellets
    
    def _load_record(self):
        if os.path.exists(RECORD_FILE):
            try:
                with open(RECORD_FILE, 'r') as f:
                    data = json.load(f)
                    return data.get('record', 0)
            except:
                return 0
        return 0
    
    def _save_record(self):
        if self.score > self.record:
            self.record = self.score
            try:
                with open(RECORD_FILE, 'w') as f:
                    json.dump({'record': self.record}, f)
            except:
                pass
    
    def update(self):
        if self.game_over or self.win:
            return
        
        self.move_count += 1
        self.pacman.update(self.maze)
        
        for ghost in self.ghosts:
            ghost.update(self.maze, self.pacman.get_position())
        
        # Colisão com pellets
        if self.pacman.get_position() in self.pellets:
            self.pellets.remove(self.pacman.get_position())
            self.score += 10
        
        # Colisão com fantasmas
        for ghost in self.ghosts:
            if self.pacman.get_position() == ghost.get_position():
                self.lives -= 1
                if self.lives <= 0:
                    self.game_over = True
                    self.game_state = "game_over"
                    self._save_record()
                else:
                    self.pacman = PacMan(5, 5)
        
        # Vitória
        if len(self.pellets) == 0:
            self.win = True
            self.game_state = "win"
            self._save_record()
    
    def draw(self):
        # Cria o grid
        screen = []
        for y in range(len(self.maze)):
            row = []
            for x in range(len(self.maze[0])):
                if self.maze[y][x] == 1:
                    row.append('#')
                elif (x, y) == self.pacman.get_position():
                    row.append('C')
                else:
                    ghost_here = None
                    for ghost in self.ghosts:
                        if (x, y) == ghost.get_position():
                            ghost_here = ghost.symbol
                            break
                    
                    if ghost_here:
                        row.append(ghost_here)
                    elif (x, y) in self.pellets:
                        row.append('.')
                    else:
                        row.append(' ')
            screen.append(''.join(row))
        
        # Limpa tela
        os.system('cls')
        
        # Exibe mapa
        print('\n'.join(screen))
        print()
        print(f"SCORE: {self.score:4d} | VIDAS: {self.lives} | RECORD: {self.record:4d} | PELLETS: {len(self.pellets):3d}")
        print("-" * GRID_WIDTH)
        
        if self.game_over:
            print(">>> GAME OVER! Voce perdeu todas as vidas <<<")
            print("Digite R para reiniciar ou Q para sair")
        elif self.win:
            print(">>> PARABENS! VOCE VENCEU! <<<")
            print("Digite R para proximo nivel ou Q para sair")
        else:
            print("W=UP | S=DOWN | A=LEFT | D=RIGHT | R=RESTART | Q=QUIT")
    
    def run(self):
        print("\n" + "="*GRID_WIDTH)
        print("PAC-MAN GAME - TERMINAL")
        print("="*GRID_WIDTH)
        print("\nControles:")
        print("  W = Cima | S = Baixo | A = Esquerda | D = Direita")
        print("  R = Reiniciar | Q = Sair")
        print("\nComece comendo os pontos (.) e evite os fantasmas (R,P,C,O)")
        print("\nVoce e representado pela letra C")
        print("\nPressione ENTER para comecar...")
        input()
        
        while True:
            self.draw()
            
            if self.game_state in ["game_over", "win"]:
                try:
                    comando = input("\nDigite sua opcao (R/Q): ").strip().upper()
                    if comando == 'R':
                        self.__init__()
                    elif comando == 'Q':
                        print("\nObrigado por jogar! Seu recorde foi: " + str(self.record))
                        break
                except:
                    pass
            else:
                try:
                    comando = input("\nDigite movimento (WSAD/RQ): ").strip().upper()
                    
                    if comando == 'W':
                        self.pacman.next_direction = Direction.UP
                    elif comando == 'S':
                        self.pacman.next_direction = Direction.DOWN
                    elif comando == 'A':
                        self.pacman.next_direction = Direction.LEFT
                    elif comando == 'D':
                        self.pacman.next_direction = Direction.RIGHT
                    elif comando == 'R':
                        self.__init__()
                        continue
                    elif comando == 'Q':
                        print("\nObrigado por jogar! Seu recorde foi: " + str(self.record))
                        break
                    
                    self.update()
                    
                except KeyboardInterrupt:
                    print("\nJogo interrompido!")
                    break
                except:
                    pass

if __name__ == "__main__":
    game = Game()
    game.run()
