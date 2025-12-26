import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D

df = pd.read_csv("poisson_variant7.csv")

x_vals = np.sort(df["x"].unique())
y_vals = np.sort(df["y"].unique())

Nx = len(x_vals)
Ny = len(y_vals)

X, Y = np.meshgrid(x_vals, y_vals, indexing="ij")

Z = np.zeros((Nx, Ny))

for _, row in df.iterrows():
    i = np.where(x_vals == row["x"])[0][0]
    j = np.where(y_vals == row["y"])[0][0]
    Z[i, j] = row["u"]

fig = plt.figure(figsize=(9, 6))
ax = fig.add_subplot(111, projection="3d")

surf = ax.plot_surface(
    X, Y, Z,
    cmap="viridis",
    linewidth=0,
    antialiased=True
)

ax.set_xlabel("x")
ax.set_ylabel("y")
ax.set_zlabel("u(x,y)")

fig.colorbar(surf, shrink=0.5)

plt.show()
