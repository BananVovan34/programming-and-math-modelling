import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

#data = pd.read_csv("heat_variant7.csv")
data = pd.read_csv("heat_nonlinear__variant7.csv")
#data = pd.read_csv("heat_nonlinear_variant7.csv")
x = data["x"]

times = data.columns[1:]

fig, ax = plt.subplots()
line, = ax.plot([], [], lw=2)

ax.set_xlim(0, 1)
ax.set_ylim(data[times].min().min(), data[times].max().max())
ax.set_xlabel("x")
ax.set_ylabel("T(x,t)")
ax.set_title("Эволюция температуры")

def init():
    line.set_data([], [])
    return line,

def update(frame):
    t = times[frame]
    line.set_data(x, data[t])
    ax.set_title(f"Эволюция температуры, t={t.split('=')[-1]}")
    return line,

ani = FuncAnimation(fig, update, frames=len(times), init_func=init, blit=True, interval=500)

plt.show()
