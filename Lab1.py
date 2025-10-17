import sys
import math
import numpy as np
from PyQt6.QtWidgets import QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QTextEdit
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

# Моя Функція
def f(x):
    return math.cos(x) * math.cosh(x) - 1

# Похідна для методу Ньютона
def df(x):
    return -math.sin(x) * math.cosh(x) + math.cos(x) * math.sinh(x)

# Метод дихотомії - 
# Перевіряє, чи функція змінює знак на відрізку [a, b].
# Поступово ділить інтервал навпіл, поки довжина не стане меншою за похибку.
# Повертає середину — це корінь.
def bisection(a, b, tol):
    fa, fb = f(a), f(b)
    if fa * fb > 0:
        raise ValueError("f(a) і f(b) мають однаковий знак. Зміни межі.")
    while abs(b - a) > tol:
        c = (a + b) / 2
        fc = f(c)
        if fa * fc <= 0:
            b, fb = c, fc
        else:
            a, fa = c, fc
    return (a + b) / 2

# Метод Ньютона
# Починає з початкового наближення x0
# Використовує похідну, щоб уточнювати значення
# Зупиняється, коли різниця між ітераціями менша за tol
def newton(x0, tol):
    x = x0
    while True:
        dfx = df(x)
        if dfx == 0:
            raise ValueError("Похідна дорівнює нулю — метод Ньютона не може продовжитись.")
        x_new = x - f(x) / dfx # Формула сама
        if abs(x_new - x) < tol:
            return x_new
        x = x_new

# Метод ітерацій
# Має параметр λ (коефіцієнт ітерацій).
# Поступово оновлює x поки зміна не стане меншою за похибку.
def iteration(x0, lam, tol):
    x = x0
    while True:
        x_new = x - lam * f(x)
        if abs(x_new - x) < tol:
            return x_new
        x = x_new

class Solver(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Чисельне розв’язання рівняння')
        self.setGeometry(200, 200, 800, 500)
        layout = QHBoxLayout(self)

        # ЧАСТИНА З ВВОДОМ
        left = QVBoxLayout()
        self.a_edit = QLineEdit('-9') # ЛІВА МЕЖА
        self.b_edit = QLineEdit('5') # ПРАВА МЕЖА
        self.x0_edit = QLineEdit('1') # початок
        self.lam_edit = QLineEdit('0.1') # Коефіцієнт лямбда
        self.tol_edit = QLineEdit('1e-4') # похибка

        # Розміщення
        for text, widget in [('a:', self.a_edit), ('b:', self.b_edit), ('x0:', self.x0_edit), ('λ:', self.lam_edit), ('похибка:', self.tol_edit)]:
            box = QHBoxLayout(); box.addWidget(QLabel(text)); box.addWidget(widget); left.addLayout(box)
        # Кнопка + розміщення
        self.solve_btn = QPushButton('Розв’язати')
        self.solve_btn.clicked.connect(self.solve)
        left.addWidget(self.solve_btn)
        # Поле результатів + розміщення
        self.output = QTextEdit(); self.output.setReadOnly(True)
        left.addWidget(self.output)

        # Права частина (графік)
        self.fig = Figure(figsize=(4, 3)) # Сам графік
        self.canvas = FigureCanvas(self.fig)

        layout.addLayout(left)
        layout.addWidget(self.canvas)

    def solve(self):
        # Перетворення в флоат
        a = float(self.a_edit.text())
        b = float(self.b_edit.text())
        x0 = float(self.x0_edit.text())
        lam = float(self.lam_edit.text())
        tol = float(self.tol_edit.text())
        # Виклик методів
        try:
            root_bis = bisection(a, b, tol)
            root_new = newton(x0, tol)
            root_it = iteration(x0, lam, tol)
        except Exception as e:
            self.output.setText(f'Помилка: {e}')
            return
        # Вивід результатів
        text = f"Метод дихотомії: {root_bis}\nМетод Ньютона: {root_new}\nМетод ітерацій: {root_it}"
        self.output.setText(text)

        # Малюємо графік
        xs = np.linspace(a, b, 400) # Крок 400 від А до Б
        ys = [f(x) for x in xs]
        self.fig.clear() # Стерти
        ax = self.fig.add_subplot(111)
        ax.plot(xs, ys, label='f(x) = cos(x)cosh(x)-1') # Крива
        ax.axhline(0, color='black', linewidth=0.8) # Вісь ох
        for r in [root_bis, root_new, root_it]: # Для коренів червона крапка
            ax.plot(r, f(r), 'ro') # Легенда
        ax.legend(); ax.grid(True) # Сетка
        self.canvas.draw() # Для пайкюте

if __name__ == '__main__':
    app = QApplication(sys.argv)
    win = Solver()
    win.show()
    sys.exit(app.exec())