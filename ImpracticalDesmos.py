import math
import random
import tkinter as tk

# SETTINGS


xMax, yMax = 20, 12              # board goes from -20 to 20 and -12 to 12
scale = 20                       # pixels per board unit
width, height = 2 * xMax * scale, 2 * yMax * scale
unitsPerTeam = 4
hitRadius = 0.7                  # hitbox size
colors = ["blue", "red"]
# how many random functions the bot will try each turn (more tries = smarter)
botTries = {"Bot - Easy": 25, "Bot - Medium": 60, "Bot - Hard": 100}

# not sure what uncapped types of math.whatevers would entail, so it's smarter to not allow that
allowed = {"sin": math.sin, "cos": math.cos, "tan": math.tan,
           "asin": math.asin, "acos": math.acos, "atan": math.atan,
           "sinh": math.sinh, "cosh": math.cosh, "tanh": math.tanh,
           "sqrt": math.sqrt, "abs": abs, "exp": math.exp,
           "ln": math.log, "log": math.log10,              # ln = natural log, log = base 10
           "floor": math.floor, "ceil": math.ceil,
           "pi": math.pi, "e": math.e, "__builtins__": {}}



# LOGIC


def makeUnits():
    """Team 0 goes on the left half of the board, team 1 on the right half."""
    units = []
    for team in [0, 1]:
        for number in range(1, unitsPerTeam + 1):
            while True:                                   # keep trying until not too close
                x = random.uniform(3, xMax - 2)
                if team == 0:
                    x = -x
                y = random.uniform(-yMax + 2, yMax - 2)
                if all(math.hypot(x - u["x"], y - u["y"]) > 3 for u in units):
                    break
            units.append({"team": team, "x": x, "y": y, "num": number, "alive": True})
    return units


def makeObstacles():
    obstacles = []
    for i in range(4):
        obstacles.append({"x": random.uniform(-12, 12),
                          "y": random.uniform(-8, 8),
                          "r": random.uniform(1, 1.6)})
    return obstacles


def evaluate(text, x):
    """Compute the typed function at x. Raises an error if it can't be computed."""
    text = text.replace("^", "**")
    if "__" in text or len(text) > 100:                    # basic safety check
        raise ValueError("not allowed")
    return float(eval(text, allowed, {"x": x}))


def traceCurve(shooter, text, units, obstacles):
    """Walk along the curve in tiny steps. Returns (points, killed units).
    The curve is y = shooter.y + f(d) - f(0), so it always starts at the shooter."""
    direction = 1 if shooter["team"] == 0 else -1         # Team Orientation
    start = evaluate(text, 0)
    points = []
    killed = []
    d = 0
    while True:
        d = d + 0.05
        x = shooter["x"] + direction * d
        if abs(x) > xMax:
            break
        try:
            y = shooter["y"] + evaluate(text, d) - start
        except Exception:                                  # for example: sqrts of negative numbers
            points.append(None)                            # None = gap in the curves
            continue
        if abs(y) > 100:
            points.append(None)
            continue
        for o in obstacles:                                # obstacle stops the curve
            if math.hypot(x - o["x"], y - o["y"]) < o["r"]:
                return points, killed
        for u in units:
            if u["alive"] and u is not shooter and u not in killed:
                if math.hypot(x - u["x"], y - u["y"]) < hitRadius:
                    killed.append(u)
        points.append((x, y))
    return points, killed


def randomFunction():
    """The bot's idea of a function: a random line, wave or parabola."""
    a = round(random.uniform(1, 6) * random.choice([-1, 1]), 1)
    b = round(random.uniform(0.3, 2), 1)
    options = [f"{round(a / 5, 2)}*x", f"{a}*sin({b}*x)", f"{a}*cos({b}*x)",
               f"{round(a / 20, 3)}*x**2"]
    return random.choice(options)


# Window
class App:
    def __init__(self, root):
        self.root = root
        root.title("Desmos but its completely impractical")
        self.opponent = tk.StringVar(value="Bot - Medium")
        self.text = tk.StringVar()

        self.banner = tk.Label(root, font=("Arial", 14, "bold"))
        self.banner.pack()
        self.canvas = tk.Canvas(root, width=width, height=height, bg="white")
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self.click)
        self.canvas.bind("<Motion>", self.showCursor)

        bottom = tk.Frame(root)
        bottom.pack(pady=4)
        tk.Label(bottom, text="y =").pack(side="left")
        entry = tk.Entry(bottom, textvariable=self.text, width=30, font=("Courier", 12))
        entry.pack(side="left")
        entry.bind("<Return>", lambda event: self.fire())
        tk.Button(bottom, text="Fire!", command=self.fire).pack(side="left", padx=4)
        tk.OptionMenu(bottom, self.opponent, "2 Players", "Bot - Easy", "Bot - Medium",
                      "Bot - Hard").pack(side="left")
        tk.Button(bottom, text="New game", command=self.newGame).pack(side="left", padx=4)
        self.message = tk.Label(root)
        self.message.pack()
        self.cursor = tk.Label(root, fg="gray")
        self.cursor.pack()

        self.timer = None
        self.newGame()

    def newGame(self):
        if self.timer:
            self.root.after_cancel(self.timer)
        self.units = makeUnits()
        self.obstacles = makeObstacles()
        self.botLevel = self.opponent.get()                # remember the choice for this game
        self.turn = 0
        self.gameOver = False
        self.curve = None
        self.startTurn()

    def startTurn(self):
        self.timer = None
        self.curve = None
        if self.botTurn():
            self.banner.config(text="Bot's turn", fg=colors[1])
            self.message.config(text="Bot is thinking...", fg="black")
            self.timer = self.root.after(800, self.botMove)
        else:
            self.banner.config(text=f"Player {self.turn + 1}'s turn", fg=colors[self.turn])
            self.message.config(text="Click one of your units, type a function and press Fire!",
                                fg="black")
        # select the first living unit of the current team
        self.selected = [u for u in self.units if u["team"] == self.turn and u["alive"]][0]
        self.draw()

    def botTurn(self):
        return self.botLevel in botTries and self.turn == 1

    def click(self, event):
        if self.gameOver or self.botTurn():
            return
        x = event.x / scale - xMax                         # pixels -> board coordinates
        y = yMax - event.y / scale
        for u in self.units:
            if u["alive"] and u["team"] == self.turn and math.hypot(u["x"] - x, u["y"] - y) < 1:
                self.selected = u
        self.draw()

    def showCursor(self, event):
        """Show where the mouse is, measured from the selected unit (the same x and y
        that the function uses), so you can aim by hovering over a target."""
        x = event.x / scale - xMax
        y = yMax - event.y / scale
        s = self.selected
        direction = 1 if s["team"] == 0 else -1
        dx = (x - s["x"]) * direction
        dy = y - s["y"]
        self.cursor.config(text=f"Cursor: x = {dx:.1f}, y = {dy:.1f} (from selected unit)")

    def fire(self):
        if self.gameOver or self.botTurn() or self.timer:
            return
        try:
            evaluate(self.text.get(), 0)                   # test the function first
        except Exception:
            self.message.config(text="Can't use that function. Try something like 2*sin(x).",
                                fg="red")
            return
        self.shoot(self.selected, self.text.get())

    def shoot(self, shooter, text):
        points, killed = traceCurve(shooter, text, self.units, self.obstacles)
        for u in killed:
            u["alive"] = False
        self.curve = (points, colors[shooter["team"]])
        own = len([u for u in killed if u["team"] == shooter["team"]])
        self.message.config(text=f"Killed {len(killed) - own} enemy and {own} of your own units.",
                            fg="black")
        self.draw()

        left = [0, 0]                                      # living units per team
        for u in self.units:
            if u["alive"]:
                left[u["team"]] += 1
        if left[0] == 0 or left[1] == 0:
            self.gameOver = True
            if left[0] == left[1]:
                self.banner.config(text="Draw!", fg="black")
            elif left[1] == 0:
                self.banner.config(text="Player 1 wins!", fg=colors[0])
            else:
                self.banner.config(text="Player 2 wins!", fg=colors[1])
            return
        self.turn = 1 - self.turn
        self.timer = self.root.after(1500, self.startTurn)    # slight pause so players can see the curve

    def botMove(self):
        """The bot tries random functions and will keep the one that scores best."""
        mine = [u for u in self.units if u["team"] == 1 and u["alive"]]
        bestScore = -1000
        best = None
        for i in range(botTries[self.botLevel]):
            shooter = random.choice(mine)
            text = randomFunction()
            killed = traceCurve(shooter, text, self.units, self.obstacles)[1]
            enemies = len([u for u in killed if u["team"] == 0])
            score = enemies * 10 - (len(killed) - enemies) * 12 + random.random()      # the random is there in case many score the same, so that it decides on one
            if score > bestScore:
                bestScore = score
                best = (shooter, text)
        self.selected = best[0]
        self.timer = None
        self.shoot(best[0], best[1])

    def draw(self):
        c = self.canvas
        c.delete("all")

        # light grid
        for g in range(-xMax, xMax + 1, 2):
            px = toPixels(g, 0)[0]
            c.create_line(px, 0, px, height, fill="#e8e8e8")
        for g in range(-yMax, yMax + 1, 2):
            py = toPixels(0, g)[1]
            c.create_line(0, py, width, py, fill="#e8e8e8")
        c.create_line(width / 2, 0, width / 2, height, fill="gray", dash=(6, 4))  # middle line

        # axes through selected unit
        s = self.selected
        if s and not self.gameOver:
            sx, sy = toPixels(s["x"], s["y"])
            direction = 1 if s["team"] == 0 else -1
            c.create_line(sx, sy, toPixels(direction * xMax, 0)[0], sy, fill="gray", dash=(3, 3))
            c.create_line(sx, 0, sx, height, fill="gray", dash=(3, 3))
            for k in range(5, 40, 5):                      # x numbers: 5, 10, 15, ...
                x = s["x"] + direction * k
                if abs(x) < xMax - 1:
                    c.create_text(toPixels(x, 0)[0], sy + 10, text=str(k), fill="gray")
            for k in [-10, -5, 5, 10]:                     # y numbers above and below
                y = s["y"] + k
                if abs(y) < yMax - 1:
                    c.create_text(sx + 12, toPixels(0, y)[1], text=str(k), fill="gray")

        for o in self.obstacles:
            px, py = toPixels(o["x"], o["y"])
            r = o["r"] * scale
            c.create_oval(px - r, py - r, px + r, py + r, fill="gray")

        if self.curve:
            points, color = self.curve
            for i in range(1, len(points)):
                a, b = points[i - 1], points[i]
                if a and b and abs(a[1] - b[1]) < 10:      # skip gaps and huge jumps (*cough* *cough* tan *cough*)
                    c.create_line(*toPixels(*a), *toPixels(*b), fill=color, width=3)

        for u in self.units:
            if u["alive"]:
                px, py = toPixels(u["x"], u["y"])
                if u is self.selected and not self.gameOver:
                    c.create_oval(px - 17, py - 17, px + 17, py + 17, outline="gold", width=3)
                c.create_oval(px - 12, py - 12, px + 12, py + 12, fill=colors[u["team"]])
                c.create_text(px, py, text=str(u["num"]), fill="white")


def toPixels(x, y):
    """Convert coordinates to canvas pixels."""
    return (x + xMax) * scale, (yMax - y) * scale


root = tk.Tk()
App(root)
root.mainloop()
