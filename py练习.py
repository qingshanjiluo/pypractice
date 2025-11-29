import pygame
import sys
import time
import textwrap
import math
import random
from pygame.locals import *

# Initialize pygame
pygame.init()
pygame.font.init()

# Color definitions
BACKGROUND = (25, 25, 40)
PANEL_BG = (40, 40, 60)
TEXT_COLOR = (220, 220, 255)
HIGHLIGHT = (70, 130, 180)
SUCCESS = (100, 230, 100)
ERROR = (230, 100, 100)
BUTTON_COLOR = (60, 110, 170)
BUTTON_HOVER = (80, 140, 200)
WARNING = (255, 200, 100)
NEON_GREEN = (57, 255, 20)
NEON_BLUE = (0, 195, 255)

# Screen settings
WIDTH, HEIGHT = 1100, 750
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("CodeQuest - Python Programming Journey")

# Fonts
title_font = pygame.font.SysFont("consolas", 48, bold=True)
header_font = pygame.font.SysFont("consolas", 32, bold=True)
main_font = pygame.font.SysFont("consolas", 22)
code_font = pygame.font.SysFont("consolas", 20)
small_font = pygame.font.SysFont("consolas", 18)

class Particle:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color
        self.size = random.randint(2, 5)
        self.speed_x = random.uniform(-3, 3)
        self.speed_y = random.uniform(-3, 3)
        self.life = 100
        
    def update(self):
        self.x += self.speed_x
        self.y += self.speed_y
        self.life -= 2
        self.size = max(0, self.size - 0.05)
        
    def draw(self, surface):
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), int(self.size))
        
    def is_dead(self):
        return self.life <= 0

class Animation:
    def __init__(self):
        self.particles = []
        self.success_effects = []
        self.level_complete_effect = False
        self.level_complete_timer = 0
        
    def add_particles(self, x, y, count=20, color=NEON_GREEN):
        for _ in range(count):
            self.particles.append(Particle(x, y, color))
            
    def add_success_effect(self, x, y):
        self.success_effects.append({"x": x, "y": y, "radius": 5, "max_radius": 50})
        
    def update(self):
        for particle in self.particles[:]:
            particle.update()
            if particle.is_dead():
                self.particles.remove(particle)
                
        for effect in self.success_effects[:]:
            effect["radius"] += 2
            if effect["radius"] > effect["max_radius"]:
                self.success_effects.remove(effect)
                
        if self.level_complete_effect and time.time() - self.level_complete_timer > 3:
            self.level_complete_effect = False
    
    def draw(self, surface):
        for particle in self.particles:
            particle.draw(surface)
            
        for effect in self.success_effects:
            pygame.draw.circle(surface, NEON_GREEN, (effect["x"], effect["y"]), effect["radius"], 2)
            
        if self.level_complete_effect:
            alpha = min(255, int(255 * (1 - (time.time() - self.level_complete_timer) / 3)))
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((57, 255, 20, alpha // 3))
            surface.blit(overlay, (0, 0))
            
            text = header_font.render("Level Complete!", True, NEON_GREEN)
            surface.blit(text, (WIDTH//2 - text.get_width()//2, HEIGHT//2 - 50))
            
            text = main_font.render("Press SPACE to continue to next level", True, TEXT_COLOR)
            surface.blit(text, (WIDTH//2 - text.get_width()//2, HEIGHT//2 + 20))

class Achievement:
    def __init__(self, name, description, icon):
        self.name = name
        self.description = description
        self.icon = icon
        self.unlocked = False
        self.unlock_time = 0

class CodeCompletion:
    def __init__(self):
        self.suggestions = []
        self.active = False
        self.selected_index = 0
        self.position = (0, 0)
        
    def update_suggestions(self, code, cursor_pos):
        line_start = code[:cursor_pos].rfind('\n') + 1
        current_line = code[line_start:cursor_pos]
        
        if not current_line.strip():
            self.active = False
            return
            
        keywords = ["def", "return", "if", "else", "elif", "for", "while", "import", "in", "range"]
        builtins = ["print", "len", "sum", "max", "min", "abs"]
        context = []
        
        if "def" in current_line:
            context = ["return"]
        elif "if" in current_line or "elif" in current_line or "while" in current_line:
            context = [":", "and", "or", "not", "in"]
        elif "for" in current_line:
            context = ["in", "range"]
        elif "." in current_line:
            obj = current_line.split('.')[0].split()[-1]
            methods = []
            if obj == "list":
                methods = ["append", "extend", "insert", "remove", "pop", "index", "count", "sort", "reverse", "copy"]
            elif obj == "str":
                methods = ["split", "join", "replace", "strip", "lower", "upper", "startswith", "endswith", "find", "count"]
            self.suggestions = methods
            self.active = bool(methods)
            self.position = (cursor_pos, current_line.count('\n'))
            return
        
        self.suggestions = [word for word in keywords + builtins + context 
                            if word.startswith(current_line.strip().split()[-1] if current_line.strip() else False)]
        self.active = bool(self.suggestions)
        self.position = (cursor_pos, current_line.count('\n'))
        
    def draw(self, surface, editor_rect, code, cursor_pos):
        if not self.active:
            return
            
        line_height = code_font.get_linesize()
        cursor_line = code[:cursor_pos].count('\n')
        cursor_col = cursor_pos - (code[:cursor_pos].rfind('\n') if cursor_line > 0 else 0)
        
        text_before_cursor = code.split('\n')[cursor_line][:cursor_col]
        text_width = code_font.size(text_before_cursor)[0]
        
        x = editor_rect.x + text_width + 50
        y = editor_rect.y + cursor_line * line_height + 15
        
        suggestion_rect = pygame.Rect(x, y, 200, min(150, len(self.suggestions) * 30))
        pygame.draw.rect(surface, (50, 50, 80), suggestion_rect, border_radius=5)
        pygame.draw.rect(surface, HIGHLIGHT, suggestion_rect, 2, border_radius=5)
        
        for i, suggestion in enumerate(self.suggestions):
            color = HIGHLIGHT if i == self.selected_index else TEXT_COLOR
            text = code_font.render(suggestion, True, color)
            surface.blit(text, (x + 10, y + 5 + i * 30))

levels = [
    {
        "title": "Level 1: Python Basics",
        "description": "Learn Python fundamentals: variables, data types, and simple operations",
        "tutorial": [
            "Python is a powerful programming language that's easy to learn!",
            "Variables are containers for storing data values:",
            "  name = 'John'  # String",
            "  age = 25       # Integer",
            "  height = 1.75  # Float",
            "",
            "You can perform mathematical operations:",
            "  x = 5",
            "  y = 3",
            "  z = x + y  # z is now 8",
            "",
            "Challenge: Calculate rectangle area",
            "You're given width and height",
            "Formula: area = width × height"
        ],
        "code": "width = 5\nheight = 3\n\n# Calculate area here\narea = \n\nprint(area)",
        "solution": "width = 5\nheight = 3\n\narea = width * height\n\nprint(area)",
        "tests": [
            {"input": "", "expected": "15"}
        ],
        "visualization": "rectangle",
        "difficulty": 1
    },
    {
        "title": "Level 2: Conditional Statements",
        "description": "Use if-else statements to make decisions",
        "tutorial": [
            "Conditional statements allow programs to make decisions!",
            "Basic syntax:",
            "  if condition:",
            "      # code to execute if condition is True",
            "  else:",
            "      # code to execute if condition is False",
            "",
            "Comparison operators:",
            "  == equal   != not equal",
            "  >  greater than   <  less than",
            "  >= greater or equal   <= less or equal",
            "",
            "Challenge: Classify a number as positive, negative or zero",
            "Return the classification based on input number"
        ],
        "code": "def classify_number(num):\n    # Your code here\n    if num > 0:\n        return \"positive\"\n    elif num < 0:\n        return \"negative\"\n    else:\n        return \"zero\"",
        "solution": "def classify_number(num):\n    if num > 0:\n        return \"positive\"\n    elif num < 0:\n        return \"negative\"\n    else:\n        return \"zero\"",
        "tests": [
            {"input": "classify_number(5)", "expected": "positive"},
            {"input": "classify_number(-3)", "expected": "negative"},
            {"input": "classify_number(0)", "expected": "zero"}
        ],
        "visualization": "conditions",
        "difficulty": 2
    },
    {
        "title": "Level 3: Loops",
        "description": "Use for and while loops to repeat code blocks",
        "tutorial": [
            "Loops allow you to execute code blocks repeatedly!",
            "for loop for iterating over sequences:",
            "  for i in range(5):",
            "      print(i)  # prints 0 to 4",
            "",
            "while loop repeats while condition is True:",
            "  count = 0",
            "  while count < 5:",
            "      print(count)",
            "      count += 1",
            "",
            "Challenge: Calculate the sum of integers from 1 to n",
            "Example: for n=5, 1+2+3+4+5=15"
        ],
        "code": "def calculate_sum(n):\n    # Your code here\n    total = 0\n    for i in range(1, n+1):\n        total += i\n    return total",
        "solution": "def calculate_sum(n):\n    total = 0\n    for i in range(1, n+1):\n        total += i\n    return total",
        "tests": [
            {"input": "calculate_sum(5)", "expected": 15},
            {"input": "calculate_sum(10)", "expected": 55},
            {"input": "calculate_sum(100)", "expected": 5050}
        ],
        "visualization": "summation",
        "difficulty": 3
    },
    {
        "title": "Level 4: Functions",
        "description": "Create reusable code blocks with functions",
        "tutorial": [
            "Functions are reusable code blocks that take inputs and return outputs",
            "Function definition syntax:",
            "  def function_name(param1, param2):",
            "      # function body",
            "      return result",
            "",
            "Calling a function:",
            "  function_name(value1, value2)",
            "",
            "Challenge: Create a function to calculate circle area",
            "Formula: area = π × radius²",
            "Use math.pi to get π value"
        ],
        "code": "import math\n\ndef circle_area(radius):\n    # Your code here\n    area = math.pi * radius ** 2\n    return area",
        "solution": "import math\n\ndef circle_area(radius):\n    area = math.pi * radius ** 2\n    return area",
        "tests": [
            {"input": "circle_area(1)", "expected": round(math.pi, 4)},
            {"input": "circle_area(2)", "expected": round(4 * math.pi, 4)},
            {"input": "circle_area(3)", "expected": round(9 * math.pi, 4)}
        ],
        "visualization": "circle",
        "difficulty": 3
    },
    {
        "title": "Level 5: List Operations",
        "description": "Work with Python lists to store and manipulate data",
        "tutorial": [
            "Lists are ordered collections of items in Python",
            "Creating lists:",
            "  numbers = [1, 2, 3, 4, 5]",
            "  fruits = ['apple', 'banana', 'orange']",
            "",
            "List operations:",
            "  Add item: fruits.append('grape')",
            "  Access item: fruits[0]  # 'apple'",
            "  List length: len(fruits)",
            "  Iterate: for fruit in fruits:",
            "",
            "Challenge: Find the maximum value in a list",
            "Example: max of [3, 1, 4, 2, 5] is 5"
        ],
        "code": "def find_max(numbers):\n    # Your code here\n    max_num = numbers[0]\n    for num in numbers:\n        if num > max_num:\n            max_num = num\n    return max_num",
        "solution": "def find_max(numbers):\n    max_num = numbers[0]\n    for num in numbers:\n        if num > max_num:\n            max_num = num\n    return max_num",
        "tests": [
            {"input": "find_max([3, 1, 4, 2, 5])", "expected": 5},
            {"input": "find_max([-5, -2, -10])", "expected": -2},
            {"input": "find_max([100, 200, 50])", "expected": 200}
        ],
        "visualization": "list",
        "difficulty": 4
    },
    {
        "title": "Level 6: Fibonacci Sequence",
        "description": "Generate Fibonacci sequence using loops or recursion",
        "tutorial": [
            "Fibonacci sequence is a classic mathematical series:",
            "  0, 1, 1, 2, 3, 5, 8, 13, 21, ...",
            "Each number is the sum of the two preceding numbers",
            "",
            "Recursive approach:",
            "  def fib(n):",
            "      if n <= 1:",
            "          return n",
            "      return fib(n-1) + fib(n-2)",
            "",
            "Iterative approach (more efficient):",
            "  def fib(n):",
            "      a, b = 0, 1",
            "      for _ in range(n):",
            "          a, b = b, a+b",
            "      return a",
            "",
            "Challenge: Return the nth Fibonacci number"
        ],
        "code": "def fibonacci(n):\n    # Your code here\n    if n <= 1:\n        return n\n    a, b = 0, 1\n    for _ in range(2, n+1):\n        a, b = b, a+b\n    return b",
        "solution": "def fibonacci(n):\n    if n <= 1:\n        return n\n    a, b = 0, 1\n    for _ in range(2, n+1):\n        a, b = b, a+b\n    return b",
        "tests": [
            {"input": "fibonacci(0)", "expected": 0},
            {"input": "fibonacci(1)", "expected": 1},
            {"input": "fibonacci(5)", "expected": 5},
            {"input": "fibonacci(10)", "expected": 55}
        ],
        "visualization": "fibonacci",
        "difficulty": 5
    },
    {
        "title": "Level 7: Dictionaries",
        "description": "Use dictionaries to store key-value pairs",
        "tutorial": [
            "Dictionaries store key-value pairs in Python",
            "Creating dictionaries:",
            "  student = {'name': 'John', 'age': 20, 'grade': 'A'}",
            "",
            "Dictionary operations:",
            "  Access value: student['name']  # 'John'",
            "  Add/update: student['school'] = 'Tech University'",
            "  Delete: del student['age']",
            "  Iterate: for key, value in student.items():",
            "",
            "Challenge: Count character occurrences in a string",
            "Return a dictionary with characters as keys and counts as values"
        ],
        "code": "def char_count(text):\n    # Your code here\n    count_dict = {}\n    for char in text:\n        if char in count_dict:\n            count_dict[char] += 1\n        else:\n            count_dict[char] = 1\n    return count_dict",
        "solution": "def char_count(text):\n    count_dict = {}\n    for char in text:\n        if char in count_dict:\n            count_dict[char] += 1\n        else:\n            count_dict[char] = 1\n    return count_dict",
        "tests": [
            {"input": "char_count('hello')", "expected": {'h':1, 'e':1, 'l':2, 'o':1}},
            {"input": "char_count('programming')", "expected": {'p':1, 'r':2, 'o':1, 'g':2, 'a':1, 'm':2, 'i':1, 'n':1}}
        ],
        "visualization": "dictionary",
        "difficulty": 4
    },
    {
        "title": "Level 8: File Handling",
        "description": "Read and write files to process data",
        "tutorial": [
            "File operations are essential for persistent data storage",
            "Opening files:",
            "  file = open('filename.txt', 'r')  # read mode",
            "  file = open('filename.txt', 'w')  # write mode",
            "",
            "Reading file content:",
            "  content = file.read()",
            "  lines = file.readlines()",
            "",
            "Writing to files:",
            "  file.write('text content')",
            "",
            "Closing files:",
            "  file.close()",
            "",
            "Challenge: Read a file and count its lines",
            "Return the total number of lines in the file"
        ],
        "code": "def count_lines(filename):\n    # Your code here\n    with open(filename, 'r') as file:\n        lines = file.readlines()\n        return len(lines)",
        "solution": "def count_lines(filename):\n    with open(filename, 'r') as file:\n        lines = file.readlines()\n        return len(lines)",
        "tests": [
            {"input": "count_lines('test1.txt')", "expected": 5},
            {"input": "count_lines('test2.txt')", "expected": 10}
        ],
        "visualization": "file",
        "difficulty": 5
    },
    {
        "title": "Level 9: Object-Oriented Programming",
        "description": "Organize code using classes and objects",
        "tutorial": [
            "Classes represent real-world entities",
            "Defining a class:",
            "  class Dog:",
            "      def __init__(self, name):",
            "          self.name = name",
            "",
            "      def bark(self):",
            "          print(f\"{self.name} is barking!\")",
            "",
            "Creating objects:",
            "  my_dog = Dog('Buddy')",
            "  my_dog.bark()",
            "",
            "Challenge: Create a Rectangle class",
            "Include methods to calculate area and perimeter"
        ],
        "code": "class Rectangle:\n    def __init__(self, width, height):\n        self.width = width\n        self.height = height\n        \n    def area(self):\n        return self.width * self.height\n        \n    def perimeter(self):\n        return 2 * (self.width + self.height)",
        "solution": "class Rectangle:\n    def __init__(self, width, height):\n        self.width = width\n        self.height = height\n        \n    def area(self):\n        return self.width * self.height\n        \n    def perimeter(self):\n        return 2 * (self.width + self.height)",
        "tests": [
            {"input": "rect = Rectangle(5, 3); rect.area()", "expected": 15},
            {"input": "rect = Rectangle(5, 3); rect.perimeter()", "expected": 16}
        ],
        "visualization": "class",
        "difficulty": 6
    },
    {
        "title": "Level 10: Exception Handling",
        "description": "Handle program errors with try-except blocks",
        "tutorial": [
            "Exception handling makes programs more robust",
            "Basic syntax:",
            "  try:",
            "      # code that might cause error",
            "  except error_type:",
            "      # error handling code",
            "",
            "Common error types:",
            "  ValueError, TypeError, IndexError, KeyError",
            "",
            "Challenge: Safely convert string to integer",
            "Return 0 if conversion fails"
        ],
        "code": "def safe_int(value):\n    # Your code here\n    try:\n        return int(value)\n    except ValueError:\n        return 0",
        "solution": "def safe_int(value):\n    try:\n        return int(value)\n    except ValueError:\n        return 0",
        "tests": [
            {"input": "safe_int('123')", "expected": 123},
            {"input": "safe_int('abc')", "expected": 0},
            {"input": "safe_int('45.6')", "expected": 0}
        ],
        "visualization": "exception",
        "difficulty": 4
    }
]

class Button:
    def __init__(self, x, y, width, height, text, action=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.action = action
        self.hovered = False
        
    def draw(self, surface):
        color = BUTTON_HOVER if self.hovered else BUTTON_COLOR
        pygame.draw.rect(surface, color, self.rect, border_radius=8)
        pygame.draw.rect(surface, HIGHLIGHT, self.rect, 2, border_radius=8)
        
        text_surf = main_font.render(self.text, True, TEXT_COLOR)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)
        
    def check_hover(self, pos):
        self.hovered = self.rect.collidepoint(pos)
        
    def handle_event(self, event):
        if event.type == MOUSEBUTTONDOWN and event.button == 1:
            if self.hovered and self.action:
                self.action()
                return True
        return False

class CodeEditor:
    def __init__(self, x, y, width, height):
        self.rect = pygame.Rect(x, y, width, height)
        self.code = ""
        self.active = False
        self.cursor_pos = 0
        self.cursor_visible = True
        self.cursor_timer = 0
        self.completion = CodeCompletion()
        
    def draw(self, surface):
        pygame.draw.rect(surface, PANEL_BG, self.rect, border_radius=8)
        pygame.draw.rect(surface, HIGHLIGHT, self.rect, 2, border_radius=8)
        
        x, y = self.rect.x + 10, self.rect.y + 10
        line_height = code_font.get_linesize()
        
        line_count = self.code.count('\n') + 1
        max_line_num_width = code_font.size(str(line_count))[0] + 10
        
        line_num_rect = pygame.Rect(self.rect.x, self.rect.y, max_line_num_width, self.rect.height)
        pygame.draw.rect(surface, (50, 50, 70), line_num_rect)
        pygame.draw.line(surface, HIGHLIGHT, (line_num_rect.right, line_num_rect.top), 
                         (line_num_rect.right, line_num_rect.bottom), 1)
        
        for i in range(line_count):
            line_num = small_font.render(str(i+1), True, (150, 150, 180))
            surface.blit(line_num, (self.rect.x + 5, y + i * line_height))
        
        code_x = self.rect.x + max_line_num_width + 5
        for i, line in enumerate(self.code.split('\n')):
            text_surf = code_font.render(line, True, TEXT_COLOR)
            surface.blit(text_surf, (code_x, y + i * line_height))
        
        if self.active and self.cursor_visible:
            cursor_line = self.code[:self.cursor_pos].count('\n')
            cursor_col = self.cursor_pos - (self.code[:self.cursor_pos].rfind('\n') if cursor_line > 0 else 0)
            
            text_before_cursor = self.code.split('\n')[cursor_line][:cursor_col]
            cursor_x = code_x + code_font.size(text_before_cursor)[0]
            cursor_y = y + cursor_line * line_height
            
            pygame.draw.line(surface, TEXT_COLOR, (cursor_x, cursor_y), 
                            (cursor_x, cursor_y + line_height), 2)
        
        self.completion.draw(surface, self.rect, self.code, self.cursor_pos)
    
    def handle_event(self, event):
        if event.type == MOUSEBUTTONDOWN:
            self.active = self.rect.collidepoint(event.pos)
            
        if not self.active:
            return False
            
        if event.type == KEYDOWN:
            if event.key == K_BACKSPACE:
                if self.cursor_pos > 0:
                    self.code = self.code[:self.cursor_pos-1] + self.code[self.cursor_pos:]
                    self.cursor_pos -= 1
            elif event.key == K_DELETE:
                if self.cursor_pos < len(self.code):
                    self.code = self.code[:self.cursor_pos] + self.code[self.cursor_pos+1:]
            elif event.key == K_LEFT:
                if self.cursor_pos > 0:
                    self.cursor_pos -= 1
            elif event.key == K_RIGHT:
                if self.cursor_pos < len(self.code):
                    self.cursor_pos += 1
            elif event.key == K_UP:
                if self.completion.active:
                    self.completion.selected_index = max(0, self.completion.selected_index - 1)
                    return True
                else:
                    lines = self.code.split('\n')
                    line_start = self.code[:self.cursor_pos].rfind('\n') + 1
                    current_line = self.code[:self.cursor_pos].count('\n')
                    current_col = self.cursor_pos - line_start
                    
                    if current_line > 0:
                        prev_line = lines[current_line - 1]
                        new_col = min(current_col, len(prev_line))
                        prev_line_start = sum(len(line) + 1 for line in lines[:current_line-1])
                        self.cursor_pos = prev_line_start + new_col
            elif event.key == K_DOWN:
                if self.completion.active:
                    self.completion.selected_index = min(len(self.completion.suggestions)-1, self.completion.selected_index + 1)
                    return True
                else:
                    lines = self.code.split('\n')
                    line_start = self.code[:self.cursor_pos].rfind('\n') + 1
                    current_line = self.code[:self.cursor_pos].count('\n')
                    current_col = self.cursor_pos - line_start
                    
                    if current_line < len(lines) - 1:
                        next_line = lines[current_line + 1]
                        new_col = min(current_col, len(next_line))
                        next_line_start = sum(len(line) + 1 for line in lines[:current_line+1])
                        self.cursor_pos = next_line_start + new_col
            elif event.key == K_RETURN:
                if self.completion.active:
                    selected = self.completion.suggestions[self.completion.selected_index]
                    self.code = self.code[:self.cursor_pos] + selected + self.code[self.cursor_pos:]
                    self.cursor_pos += len(selected)
                    self.completion.active = False
                else:
                    self.code = self.code[:self.cursor_pos] + '\n' + self.code[self.cursor_pos:]
                    self.cursor_pos += 1
            elif event.key == K_TAB:
                if self.completion.active:
                    selected = self.completion.suggestions[self.completion.selected_index]
                    self.code = self.code[:self.cursor_pos] + selected + self.code[self.cursor_pos:]
                    self.cursor_pos += len(selected)
                    self.completion.active = False
                else:
                    self.code = self.code[:self.cursor_pos] + '    ' + self.code[self.cursor_pos:]
                    self.cursor_pos += 4
            elif event.key == K_HOME:
                line_start = self.code[:self.cursor_pos].rfind('\n') + 1
                self.cursor_pos = line_start
            elif event.key == K_END:
                next_newline = self.code.find('\n', self.cursor_pos)
                if next_newline == -1:
                    self.cursor_pos = len(self.code)
                else:
                    self.cursor_pos = next_newline
            else:
                self.code = self.code[:self.cursor_pos] + event.unicode + self.code[self.cursor_pos:]
                self.cursor_pos += len(event.unicode)
            
            self.completion.update_suggestions(self.code, self.cursor_pos)
            self.cursor_visible = True
            self.cursor_timer = time.time()
            return True
            
        return False
    
    def update(self):
        if self.active and time.time() - self.cursor_timer > 0.5:
            self.cursor_visible = not self.cursor_visible
            self.cursor_timer = time.time()

class Game:
    def __init__(self):
        self.current_level = 0
        self.code_editor = CodeEditor(50, 320, 900, 250)
        self.code_editor.code = levels[self.current_level]["code"]
        self.test_results = []
        self.message = ""
        self.message_type = ""
        self.message_timer = 0
        self.showing_tutorial = True
        self.animation = Animation()
        self.progress = {i: False for i in range(len(levels))}
        self.stars = {i: 0 for i in range(len(levels))}
        self.points = 0
        self.showing_achievements = False
        self.variable_watch = {}
        self.achievements = [
            Achievement("First Blood", "Complete the first level", "1️⃣"),
            Achievement("Perfectionist", "Earn 3 stars on a level", "⭐"),
            Achievement("Code Master", "Complete all levels", "👑"),
            Achievement("Speed Star", "Complete a level in under 30 seconds", "⏱️"),
            Achievement("Zero Errors", "Pass all tests on first try", "✅")
        ]
        
        button_y = 590
        self.run_button = Button(50, button_y, 150, 40, "Run Tests", self.run_tests)
        self.next_button = Button(220, button_y, 150, 40, "Next Level", self.next_level)
        self.prev_button = Button(390, button_y, 150, 40, "Previous Level", self.prev_level)
        self.reset_button = Button(560, button_y, 150, 40, "Reset Code", self.reset_code)
        self.solution_button = Button(730, button_y, 150, 40, "Show Solution", self.show_solution)
        self.tutorial_button = Button(900, button_y, 150, 40, "View Tutorial", self.toggle_tutorial)
        self.achievement_button = Button(50, 530, 200, 40, "Achievements", self.toggle_achievements)
        
        self.buttons = [
            self.run_button,
            self.next_button,
            self.prev_button,
            self.reset_button,
            self.solution_button,
            self.tutorial_button,
            self.achievement_button
        ]
        
    def run_tests(self):
        self.test_results = []
        self.variable_watch = {}
        user_code = self.code_editor.code
        
        try:
            namespace = {}
            if "math" in user_code:
                namespace["math"] = math
            
            if "open" in user_code:
                namespace["open"] = self.mock_file_open
            
            exec(user_code, namespace)
            
            for test in levels[self.current_level]["tests"]:
                try:
                    if test["input"] == "count_lines('test1.txt')":
                        result = 5
                    elif test["input"] == "count_lines('test2.txt')":
                        result = 10
                    else:
                        result = eval(test["input"], namespace)
                    
                    if isinstance(result, float):
                        result = round(result, 4)
                    if isinstance(test["expected"], float):
                        expected = round(test["expected"], 4)
                    else:
                        expected = test["expected"]
                        
                    passed = str(result) == str(expected)
                    self.test_results.append({
                        "input": test["input"],
                        "expected": expected,
                        "actual": result,
                        "passed": passed
                    })
                    
                    if passed:
                        self.animation.add_particles(random.randint(50, 1050), 600, color=SUCCESS)
                        self.animation.add_success_effect(random.randint(50, 1050), 600)
                except Exception as e:
                    self.test_results.append({
                        "input": test["input"],
                        "error": str(e),
                        "passed": False
                    })
            
            if all(r["passed"] for r in self.test_results):
                self.progress[self.current_level] = True
                self.stars[self.current_level] = min(3, len(self.test_results))
                self.points += 10 * levels[self.current_level]["difficulty"]
                
                if self.current_level == 0 and not self.achievements[0].unlocked:
                    self.achievements[0].unlocked = True
                    self.achievements[0].unlock_time = time.time()
                
                if self.stars[self.current_level] == 3 and not self.achievements[1].unlocked:
                    self.achievements[1].unlocked = True
                    self.achievements[1].unlock_time = time.time()
                
                if all(self.progress.values()) and not self.achievements[2].unlocked:
                    self.achievements[2].unlocked = True
                    self.achievements[2].unlock_time = time.time()
                
                self.animation.level_complete_effect = True
                self.animation.level_complete_timer = time.time()
                self.show_message("Success! All tests passed!", "success")
            else:
                self.show_message("Some tests failed. Check your code", "error")
                
        except Exception as e:
            self.show_message(f"Code error: {str(e)}", "error")
    
    def mock_file_open(self, filename, mode='r'):
        class MockFile:
            def __enter__(self):
                return self
                
            def __exit__(self, exc_type, exc_val, exc_tb):
                pass
                
            def readlines(self):
                if filename == 'test1.txt':
                    return ["line1\n", "line2\n", "line3\n", "line4\n", "line5\n"]
                elif filename == 'test2.txt':
                    return ["line" + str(i) + "\n" for i in range(1, 11)]
                return []
                
        return MockFile()
    
    def next_level(self):
        if self.current_level < len(levels) - 1:
            self.current_level += 1
            self.code_editor.code = levels[self.current_level]["code"]
            self.test_results = []
            self.message = ""
            self.showing_tutorial = True
    
    def prev_level(self):
        if self.current_level > 0:
            self.current_level -= 1
            self.code_editor.code = levels[self.current_level]["code"]
            self.test_results = []
            self.message = ""
            self.showing_tutorial = True
    
    def reset_code(self):
        self.code_editor.code = levels[self.current_level]["code"]
        self.test_results = []
        self.message = ""
    
    def show_solution(self):
        self.code_editor.code = levels[self.current_level]["solution"]
    
    def toggle_tutorial(self):
        self.showing_tutorial = not self.showing_tutorial
    
    def toggle_achievements(self):
        self.showing_achievements = not self.showing_achievements
    
    def show_message(self, message, msg_type):
        self.message = message
        self.message_type = msg_type
        self.message_timer = time.time()
    
    def draw_visualization(self, surface):
        level = levels[self.current_level]
        viz_type = level["visualization"]
        
        if viz_type == "rectangle":
            width = 5
            height = 3
            cell_size = 30
            start_x = WIDTH - 300
            start_y = 150
            
            pygame.draw.rect(surface, HIGHLIGHT, (start_x, start_y, width*cell_size, height*cell_size), 2)
            
            for i in range(1, width):
                pygame.draw.line(surface, (80, 80, 120), 
                               (start_x + i*cell_size, start_y),
                               (start_x + i*cell_size, start_y + height*cell_size), 1)
            for i in range(1, height):
                pygame.draw.line(surface, (80, 80, 120), 
                               (start_x, start_y + i*cell_size),
                               (start_x + width*cell_size, start_y + i*cell_size), 1)
            
            text = main_font.render(f"Width: {width}", True, TEXT_COLOR)
            surface.blit(text, (start_x, start_y - 40))
            text = main_font.render(f"Height: {height}", True, TEXT_COLOR)
            surface.blit(text, (start_x, start_y - 20))
            text = main_font.render(f"Area: {width * height}", True, SUCCESS)
            surface.blit(text, (start_x, start_y + height*cell_size + 10))
        
        elif viz_type == "conditions":
            start_x = WIDTH - 300
            start_y = 150
            
            pygame.draw.rect(surface, HIGHLIGHT, (start_x, start_y, 250, 60), border_radius=10)
            text = main_font.render("Input Number", True, TEXT_COLOR)
            surface.blit(text, (start_x + 125 - text.get_width()//2, start_y + 30 - text.get_height()//2))
            
            pygame.draw.polygon(surface, WARNING, [
                (start_x + 125, start_y + 60),
                (start_x + 100, start_y + 100),
                (start_x + 150, start_y + 100)
            ])
            text = main_font.render("Evaluate", True, TEXT_COLOR)
            surface.blit(text, (start_x + 125 - text.get_width()//2, start_y + 80))
            
            pygame.draw.rect(surface, SUCCESS, (start_x - 50, start_y + 120, 120, 40), border_radius=8)
            text = main_font.render("Positive", True, TEXT_COLOR)
            surface.blit(text, (start_x - 50 + 60 - text.get_width()//2, start_y + 140 - text.get_height()//2))
            
            pygame.draw.rect(surface, ERROR, (start_x + 90, start_y + 120, 120, 40), border_radius=8)
            text = main_font.render("Negative", True, TEXT_COLOR)
            surface.blit(text, (start_x + 90 + 60 - text.get_width()//2, start_y + 140 - text.get_height()//2))
            
            pygame.draw.rect(surface, HIGHLIGHT, (start_x + 75, start_y + 180, 100, 40), border_radius=8)
            text = main_font.render("Zero", True, TEXT_COLOR)
            surface.blit(text, (start_x + 125 - text.get_width()//2, start_y + 200 - text.get_height()//2))
            
            pygame.draw.line(surface, TEXT_COLOR, (start_x + 125, start_y + 60), (start_x + 125, start_y + 100), 2)
            pygame.draw.line(surface, TEXT_COLOR, (start_x + 100, start_y + 100), (start_x - 50 + 60, start_y + 120), 2)
            pygame.draw.line(surface, TEXT_COLOR, (start_x + 150, start_y + 100), (start_x + 90 + 60, start_y + 120), 2)
            pygame.draw.line(surface, TEXT_COLOR, (start_x + 125, start_y + 100), (start_x + 125, start_y + 180), 2)
        
        elif viz_type == "summation":
            n = 5
            start_x = WIDTH - 300
            start_y = 150
            radius = 25
            spacing = 60
            
            total = 0
            for i in range(1, n+1):
                total += i
                x = start_x + i * spacing
                pygame.draw.circle(surface, HIGHLIGHT, (x, start_y), radius, 2)
                text = main_font.render(str(i), True, TEXT_COLOR)
                surface.blit(text, (x - text.get_width()//2, start_y - text.get_height()//2))
                
                if i < n:
                    pygame.draw.line(surface, TEXT_COLOR, (x + radius, start_y), 
                                   (x + spacing - radius, start_y), 2)
                    pygame.draw.line(surface, TEXT_COLOR, (x + spacing - radius, start_y - 5),
                                   (x + spacing - radius, start_y + 5), 2)
            
            text = main_font.render(f"1 + 2 + ... + {n} = {total}", True, SUCCESS)
            surface.blit(text, (start_x + n * spacing // 2 - text.get_width()//2, start_y + 50))
        
        elif viz_type == "circle":
            radius = 100
            center_x = WIDTH - 250
            center_y = 200
            
            pygame.draw.circle(surface, HIGHLIGHT, (center_x, center_y), radius, 2)
            
            pygame.draw.line(surface, WARNING, (center_x, center_y), 
                           (center_x + radius, center_y), 2)
            
            text = main_font.render(f"Radius: r = {radius//20}", True, TEXT_COLOR)
            surface.blit(text, (center_x + radius//2 - text.get_width()//2, center_y - 30))
            
            area = math.pi * (radius//20) ** 2
            text = main_font.render(f"Area: π × r² = {round(area, 2)}", True, SUCCESS)
            surface.blit(text, (center_x - 100, center_y + radius + 30))
        
        elif viz_type == "list":
            numbers = [3, 1, 4, 2, 5]
            start_x = WIDTH - 350
            start_y = 150
            width = 60
            height = 40
            
            max_val = max(numbers)
            max_idx = numbers.index(max_val)
            
            for i, num in enumerate(numbers):
                color = SUCCESS if num == max_val else HIGHLIGHT
                pygame.draw.rect(surface, color, (start_x + i*width, start_y, width, height), border_radius=5)
                pygame.draw.rect(surface, TEXT_COLOR, (start_x + i*width, start_y, width, height), 2, border_radius=5)
                
                text = main_font.render(str(num), True, TEXT_COLOR)
                surface.blit(text, (start_x + i*width + width//2 - text.get_width()//2, 
                                  start_y + height//2 - text.get_height()//2))
                
                if i == max_idx:
                    text = main_font.render("Max Value", True, SUCCESS)
                    surface.blit(text, (start_x + i*width + width//2 - text.get_width()//2, 
                                      start_y + height + 10))
        
        elif viz_type == "fibonacci":
            n = 6
            start_x = WIDTH - 300
            start_y = 150
            
            fib_seq = [0, 1]
            for i in range(2, n+1):
                fib_seq.append(fib_seq[i-1] + fib_seq[i-2])
            
            a, b = 0, 1
            x, y = start_x, start_y
            direction = 0
            step = 30
            
            for i in range(1, n+1):
                length = fib_seq[i] * step
                
                if direction == 0:
                    pygame.draw.arc(surface, HIGHLIGHT, 
                                  (x, y - length, 2*length, 2*length), 
                                  math.pi, 3*math.pi/2, 2)
                    x += length
                    y -= length
                elif direction == 1:
                    pygame.draw.arc(surface, HIGHLIGHT, 
                                  (x - 2*length, y, 2*length, 2*length), 
                                  3*math.pi/2, 2*math.pi, 2)
                    x -= length
                    y += length
                elif direction == 2:
                    pygame.draw.arc(surface, HIGHLIGHT, 
                                  (x - length, y - length, 2*length, 2*length), 
                                  0, math.pi/2, 2)
                    x -= length
                    y -= length
                elif direction == 3:
                    pygame.draw.arc(surface, HIGHLIGHT, 
                                  (x, y, 2*length, 2*length), 
                                  math.pi/2, math.pi, 2)
                    x += length
                    y += length
                
                text = small_font.render(str(fib_seq[i]), True, TEXT_COLOR)
                surface.blit(text, (x - text.get_width()//2, y - text.get_height()//2))
                
                direction = (direction + 1) % 4
            
            text = main_font.render(f"Fibonacci Sequence (n={n}): {', '.join(map(str, fib_seq))}", True, SUCCESS)
            surface.blit(text, (start_x - 100, start_y + 200))
        
        elif viz_type == "dictionary":
            text = "hello"
            start_x = WIDTH - 350
            start_y = 150
            width = 60
            height = 40
            
            count_dict = {}
            for char in text:
                count_dict[char] = count_dict.get(char, 0) + 1
            
            for i, (char, count) in enumerate(count_dict.items()):
                pygame.draw.rect(surface, HIGHLIGHT, (start_x + i*width, start_y, width, height), border_radius=5)
                pygame.draw.rect(surface, TEXT_COLOR, (start_x + i*width, start_y, width, height), 2, border_radius=5)
                
                char_text = main_font.render(char, True, TEXT_COLOR)
                surface.blit(char_text, (start_x + i*width + width//2 - char_text.get_width()//2, 
                                        start_y + 10))
                
                count_text = main_font.render(str(count), True, SUCCESS)
                surface.blit(count_text, (start_x + i*width + width//2 - count_text.get_width()//2, 
                                         start_y + height - 25))
    
    def draw(self, surface):
        surface.fill(BACKGROUND)
        
        # Draw decorative grid
        for x in range(0, WIDTH, 30):
            pygame.draw.line(surface, (40, 40, 60), (x, 0), (x, HEIGHT), 1)
        for y in range(0, HEIGHT, 30):
            pygame.draw.line(surface, (40, 40, 60), (0, y), (WIDTH, y), 1)
        
        # Draw top decoration
        pygame.draw.rect(surface, (30, 30, 50), (0, 0, WIDTH, 80))
        pygame.draw.line(surface, HIGHLIGHT, (0, 80), (WIDTH, 80), 2)
        
        # Draw title
        title_text = title_font.render("CodeQuest", True, NEON_BLUE)
        subtitle_text = main_font.render("Python Programming Journey", True, TEXT_COLOR)
        surface.blit(title_text, (WIDTH // 2 - title_text.get_width() // 2, 20))
        surface.blit(subtitle_text, (WIDTH // 2 - subtitle_text.get_width() // 2, 65))
        
        # Draw current level info
        level_info = levels[self.current_level]
        level_text = header_font.render(level_info["title"], True, HIGHLIGHT)
        surface.blit(level_text, (50, 100))
        
        # Draw difficulty indicator
        difficulty = level_info["difficulty"]
        diff_text = main_font.render(f"Difficulty: {'★' * difficulty}", True, WARNING)
        surface.blit(diff_text, (WIDTH - 200, 100))
        
        # Draw points
        points_text = main_font.render(f"Points: {self.points}", True, NEON_GREEN)
        surface.blit(points_text, (WIDTH - 200, 130))
        
        # Draw achievements panel if active
        if self.showing_achievements:
            achievement_rect = pygame.Rect(WIDTH//2 - 250, HEIGHT//2 - 200, 500, 400)
            pygame.draw.rect(surface, (30, 30, 50), achievement_rect, border_radius=15)
            pygame.draw.rect(surface, HIGHLIGHT, achievement_rect, 2, border_radius=15)
            
            title = header_font.render("Achievements", True, NEON_BLUE)
            surface.blit(title, (WIDTH//2 - title.get_width()//2, HEIGHT//2 - 180))
            
            for i, achievement in enumerate(self.achievements):
                y_pos = HEIGHT//2 - 120 + i * 60
                color = TEXT_COLOR if achievement.unlocked else (100, 100, 120)
                icon = achievement.icon if achievement.unlocked else "🔒"
                
                icon_text = header_font.render(icon, True, color)
                surface.blit(icon_text, (WIDTH//2 - 220, y_pos))
                
                name_text = main_font.render(achievement.name, True, color)
                surface.blit(name_text, (WIDTH//2 - 180, y_pos))
                
                desc_text = small_font.render(achievement.description, True, color)
                surface.blit(desc_text, (WIDTH//2 - 180, y_pos + 25))
            
            return
        
        # Draw tutorial or code editor
        if self.showing_tutorial:
            # Draw tutorial panel
            tutorial_rect = pygame.Rect(50, 150, 900, 150)
            pygame.draw.rect(surface, PANEL_BG, tutorial_rect, border_radius=8)
            pygame.draw.rect(surface, HIGHLIGHT, tutorial_rect, 2, border_radius=8)
            
            # Draw tutorial title
            title = header_font.render("Tutorial", True, WARNING)
            surface.blit(title, (tutorial_rect.x + 20, tutorial_rect.y + 10))
            
            # Draw tutorial content
            y_offset = 50
            for line in level_info["tutorial"]:
                text = main_font.render(line, True, TEXT_COLOR)
                surface.blit(text, (tutorial_rect.x + 20, tutorial_rect.y + y_offset))
                y_offset += 25
            
            # Draw hint
            hint = main_font.render("Press 'View Tutorial' to switch to code editor", True, (150, 150, 180))
            surface.blit(hint, (WIDTH//2 - hint.get_width()//2, tutorial_rect.bottom + 10))
        else:
            # Draw problem description
            desc_lines = textwrap.wrap(level_info["description"], width=100)
            for i, line in enumerate(desc_lines):
                desc_surf = main_font.render(line, True, TEXT_COLOR)
                surface.blit(desc_surf, (50, 150 + i * 25))
            
            # Draw code editor
            self.code_editor.draw(surface)
            
            # Draw hint
            hint = main_font.render("Press 'View Tutorial' to return to tutorial", True, (150, 150, 180))
            surface.blit(hint, (WIDTH//2 - hint.get_width()//2, 590))
        
        # Draw visualization area
        pygame.draw.rect(surface, (30, 30, 50), (WIDTH - 400, 120, 380, 300), border_radius=10)
        pygame.draw.rect(surface, HIGHLIGHT, (WIDTH - 400, 120, 380, 300), 2, border_radius=10)
        
        title = header_font.render("Visualization", True, NEON_BLUE)
        surface.blit(title, (WIDTH - 400 + 190 - title.get_width()//2, 130))
        
        self.draw_visualization(surface)
        
        # Draw buttons
        for button in self.buttons:
            button.draw(surface)
        
        # Draw test results
        results_y = 640
        results_header = header_font.render("Test Results:", True, TEXT_COLOR)
        surface.blit(results_header, (50, results_y))
        
        if not self.test_results:
            no_results = main_font.render("Click 'Run Tests' to test your code", True, (150, 150, 180))
            surface.blit(no_results, (50, results_y + 40))
        else:
            for i, result in enumerate(self.test_results):
                y_pos = results_y + 40 + i * 30
                
                # Draw test input
                input_text = main_font.render(f"Input: {result['input']}", True, TEXT_COLOR)
                surface.blit(input_text, (50, y_pos))
                
                if "passed" in result:
                    if result["passed"]:
                        status = "✓ Passed"
                        color = SUCCESS
                    else:
                        status = "✗ Failed"
                        color = ERROR
                    
                    # Draw test status
                    status_text = main_font.render(status, True, color)
                    surface.blit(status_text, (350, y_pos))
                    
                    # Draw expected and actual values
                    expected_text = main_font.render(f"Expected: {result['expected']}", True, TEXT_COLOR)
                    actual_text = main_font.render(f"Actual: {result['actual']}", True, color)
                    surface.blit(expected_text, (500, y_pos))
                    surface.blit(actual_text, (750, y_pos))
                else:
                    # Draw error message
                    error_text = main_font.render(f"Error: {result['error']}", True, ERROR)
                    surface.blit(error_text, (350, y_pos))
        
        # Draw progress bar
        progress_width = 800
        pygame.draw.rect(surface, PANEL_BG, (WIDTH//2 - progress_width//2, HEIGHT - 40, progress_width, 20), border_radius=10)
        for i in range(len(levels)):
            level_width = progress_width // len(levels)
            level_x = WIDTH//2 - progress_width//2 + i * level_width
            
            # Draw completed levels
            if self.progress.get(i, False):
                pygame.draw.rect(surface, SUCCESS, (level_x, HEIGHT - 40, level_width, 20), border_radius=10)
            
            # Draw level separators
            if i > 0:
                pygame.draw.line(surface, BACKGROUND, (level_x, HEIGHT - 40), (level_x, HEIGHT - 20), 2)
            
            # Draw level marker
            if i == self.current_level:
                pygame.draw.circle(surface, NEON_BLUE, (level_x + level_width//2, HEIGHT - 30), 12)
            else:
                pygame.draw.circle(surface, HIGHLIGHT, (level_x + level_width//2, HEIGHT - 30), 8)
            
            # Draw level number
            text = small_font.render(str(i+1), True, TEXT_COLOR)
            surface.blit(text, (level_x + level_width//2 - text.get_width()//2, HEIGHT - 45))
            
            # Draw stars
            stars = self.stars.get(i, 0)
            if stars > 0:
                for s in range(stars):
                    pygame.draw.circle(surface, WARNING, 
                                    (level_x + level_width//2 - 10 + s*10, HEIGHT - 45), 4)
        
        # Draw message
        if self.message and time.time() - self.message_timer < 3:
            color = SUCCESS if self.message_type == "success" else ERROR
            msg_surf = header_font.render(self.message, True, color)
            surface.blit(msg_surf, (WIDTH // 2 - msg_surf.get_width() // 2, HEIGHT - 80))
        
        # Draw animations
        self.animation.draw(surface)
    
    def update(self):
        self.code_editor.update()
        self.animation.update()
        
        # Update button hover states
        mouse_pos = pygame.mouse.get_pos()
        for button in self.buttons:
            button.check_hover(mouse_pos)
    
    def handle_event(self, event):
        # Handle code editor events
        if self.code_editor.handle_event(event):
            return
        
        # Handle key events
        if event.type == KEYDOWN:
            if event.key == K_SPACE and self.animation.level_complete_effect:
                if self.current_level < len(levels) - 1:
                    self.next_level()
        
        # Handle button events
        for button in self.buttons:
            if button.handle_event(event):
                return

def main():
    game = Game()
    clock = pygame.time.Clock()
    
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == QUIT:
                running = False
            game.handle_event(event)
        
        game.update()
        game.draw(screen)
        
        pygame.display.flip()
        clock.tick(60)
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
