**Demo video:** https://youtu.be/Iuk5GAzaVMc

# Impractical Desmos

A two-player (or player-vs-bot) game where your weapon is a math function. Each side has 4 units scattered randomly on its half of the board. On your turn, click one of your units, type a function of `x` (like `3*sin(x)`), and fire. The curve starts at your unit and kills every unit it touches, including your own. Gray circles are obstacles that block the curve. The last side with units left wins.

## Features
- Included functions: `sin`, `cos`, `tan`, `asin`, `acos`, `atan`, `sinh`, `cosh`, `tanh`, `sqrt`, `abs`, `exp`, `ln` (natural log), `log` (base 10), `floor`, `ceil`, the constants `pi` and `e`, and `^` for powers.
- Functions must be defined at x = 0 (the curve starts at your unit), so use `ln(x+1)` instead of `ln(x)`.
- The curve always starts at the unit you selected (the function is shifted vertically so f(0) = 0).
- A grid, plus axes through your selected unit with numbers, so you can read off where to aim.
- A live cursor readout: hover over a target to see its x and y relative to your unit.
- Random board every game, with obstacles.
- Play against a friend (2 Players) or against a bot with three levels.
- The bot tries random functions each turn and fires the best one: Easy tries 25, Medium 60, Hard 100.

## Installation
You need Python 3 with Tkinter (included with most Python installs; on Ubuntu: `sudo apt install python3-tk`). No other packages are needed.

```bash
git clone https://github.com/MarinaZavala/ImpracticalDesmos
cd ImpracticalDesmos
python app.py
```

## How to play
1. Click one of your units (a gold ring shows which is selected).
2. Type a function in the box, e.g. `0.5*x`, `4*sin(x)` or `x^2/10`. Write multiplication with `*` (`2*x`, not `2x`).
3. Press **Fire!** or Enter. Blue shoots to the right, red shoots to the left.
4. Pick an opponent from the dropdown (2 Players, or Bot - Easy / Medium / Hard) and press **New game**.

## Lessons Learned
this is hard :(
How incredibly annoying randomly generated things can be (clipping and inconvenient locations for example)
the importance of player input and how important it is to give the player information

## Opportunities
at the moment, bots just randomly try different things until they get the best score. Were I to have more brainpower I would have liked to have had a smarter AI. other than that maybe adding animations for the sake of dramatic effect.
## Wins
it is fun, though sometimes the bots can't hit you because you are behind a rock. but it genuinely is fun to play, especially with friends through a call. 
