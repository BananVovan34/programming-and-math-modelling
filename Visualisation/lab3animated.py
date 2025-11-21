import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

data = np.loadtxt("wave_variant7.csv", delimiter=",", skiprows=1)
x = data[:,0]
U = data[:,1:]
t_labels = open("wave_variant7.csv").readline().strip().split(',')[1:]
t = [float(l.split('=')[1]) for l in t_labels]

fig, ax = plt.subplots()
line, = ax.plot(x, U[:,0])
ax.set_ylim(U.min(), U.max())
ax.set_xlabel("x")
ax.set_ylabel("u(x,t)")

def update(frame):
    line.set_ydata(U[:,frame])
    ax.set_title(f"t = {t[frame]:.2f}")
    return line,

ani = FuncAnimation(fig, update, frames=len(t), interval=300, repeat=True)
plt.show()
