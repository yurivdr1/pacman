import random
import json
import os
import sys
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
        return maze[y][x] != 1  # 1 = parede
    
    def get_position(self):
        return (self.x, self.y)

class Ghost:
    def __init__(self, x, y, symbol, speed=2):
        self.x = x
        self.y = y
        self.symbol = symbol
        self.speed = speed
        self.move_counter = 0
        self.direction = random.choice(list(Direction)[:-1])  # Sem NONE
        
    def update(self, maze, pacman_pos):
        self.move_counter += 1
        if self.move_counter >= self.speed:
            self.move_counter = 0
            self._move(maze, pacman_pos)
    
    def _move(self, maze, pacman_pos):
        # Tenta se mover em direção ao Pacman com alguma aleatoriedade
        if random.random() < 0.1:  # 10% de chance de movimento aleatório
            self.direction = random.choice(list(Direction)[:-1])
        
        next_x = self.x + self.direction.value[0]
        next_y = self.y + self.direction.value[1]
        
        # Se não pode se mover, escolhe direção aleatória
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
            Ghost(15, 10, 'R', speed=3),  # Red
            Ghost(18, 10, 'P', speed=3),  # Pink
            Ghost(15, 12, 'C', speed=2),  # Cyan
            Ghost(18, 12, 'O', speed=2),  # Orange
        ]
        
        self.score = 0
        self.lives = 3
        self.game_over = False
        self.win = False
        self.record = self._load_record()
        self.pellet_points = 10
        self.ghost_points = 200
        
    def _create_maze(self):
        """Cria um labirinto simples"""
        maze = [[0 for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
        
        # Adiciona paredes nas bordas
        for x in range(GRID_WIDTH):
            maze[0][x] = 1
            maze[GRID_HEIGHT-1][x] = 1
        for y in range(GRID_HEIGHT):
            maze[y][0] = 1
            maze[y][GRID_WIDTH-1] = 1
        
        # Adiciona algumas paredes internas
        for y in range(4, GRID_HEIGHT-3, 6):
            for x in range(3, GRID_WIDTH-3, 8):
                for dy in range(3):
                    for dx in range(4):
                        if y+dy < GRID_HEIGHT and x+dx < GRID_WIDTH:
                            maze[y+dy][x+dx] = 1
        
        return maze
    
    def _create_pellets(self):
        """Cria pellets em posições vazias"""
        pellets = set()
        for y in range(len(self.maze)):
            for x in range(len(self.maze[0])):
                if self.maze[y][x] == 0:
                    if (x, y) not in [(5, 5), (15, 10), (18, 10), (15, 12), (18, 12)]:
                        if random.random() < 0.6:
                            pellets.add((x, y))
        return pellets
    
    def _load_record(self):
        """Carrega o record do arquivo"""
        if os.path.exists(RECORD_FILE):
            try:
                with open(RECORD_FILE, 'r') as f:
                    data = json.load(f)
                    return data.get('record', 0)
            except:
                return 0
        return 0
    
    def _save_record(self):
        """Salva o record no arquivo"""
        if self.score > self.record:
            self.record = self.score
            with open(RECORD_FILE, 'w') as f:
                json.dump({'record': self.record}, f)
    
    def update(self):
        """Atualiza lógica do jogo"""
        if self.game_over or self.win:
            return
        
        self.pacman.update(self.maze)
        
        for ghost in self.ghosts:
            ghost.update(self.maze, self.pacman.get_position())
        
        # Verifica colisão com pellets
        if self.pacman.get_position() in self.pellets:
            self.pellets.remove(self.pacman.get_position())
            self.score += self.pellet_points
        
        # Verifica colisão com fantasmas
        for ghost in self.ghosts:
            if self.pacman.get_position() == ghost.get_position():
                self.lives -= 1
                if self.lives <= 0:
                    self.game_over = True
                    self._save_record()
                else:
                    self.pacman = PacMan(5, 5)
        
        # Verifica vitória
        if len(self.pellets) == 0:
            self.win = True
            self._save_record()
    
    def draw(self):
        """Desenha o jogo no terminal"""
        screen = []
        
        # Cria o grid
        for y in range(len(self.maze)):
            row = []
            for x in range(len(self.maze[0])):
                if self.maze[y][x] == 1:
                    row.append('#')
                elif (x, y) == self.pacman.get_position():
                    row.append('C')
                else:
                    # Verifica se tem fantasma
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
        
        # Limpa a tela
        os.system('cls' if os.name == 'nt' else 'clear')
        
        # Exibe o jogo
        print('\n'.join(screen))
        print()
        print(f"Score: {self.score}  |  Vidas: {self.lives}  |  Record: {self.record}  |  Pellets: {len(self.pellets)}")
        
        if self.game_over:
            print("\n>>> GAME OVER <<<")
            print("Digite 'r' para reiniciar ou 'q' para sair")
        
        if self.win:
            print("\n>>> VOCÊ VENCEU! <<<")
            print("Digite 'r' para próximo nível ou 'q' para sair")
    
    def get_input(self):
        """Obtém entrada do usuário"""
        try:
            key = input().lower()
            if key == 'w':
                self.pacman.next_direction = Direction.UP
            elif key == 's':
                self.pacman.next_direction = Direction.DOWN
            elif key == 'a':
                self.pacman.next_direction = Direction.LEFT
            elif key == 'd':
                self.pacman.next_direction = Direction.RIGHT
            elif key == 'r':
                return 'restart'
            elif key == 'q':
                return 'quit'
        except:
            pass
        return None
    
    def run(self):
        """Loop principal do jogo"""
        print("=== PAC-MAN GAME ===")
        print("Controles: W=Cima, S=Baixo, A=Esquerda, D=Direita")
        print("R=Reiniciar, Q=Sair")
        print()
        input("Pressione ENTER para começar...")
        
        while True:
            self.draw()
            
            if self.game_over or self.win:
                action = self.get_input()
                if action == 'restart':
                    self.__init__()
                elif action == 'quit':
                    print("Obrigado por jogar!")
                    break
            else:
                self.update()
                action = self.get_input()
                if action == 'quit':
                    print("Obrigado por jogar!")
                    break

if __name__ == "__main__":
    game = Game()
    game.run()
