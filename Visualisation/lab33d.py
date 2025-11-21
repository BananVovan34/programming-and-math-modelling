import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D

data = np.loadtxt("wave_variant7.csv", delimiter=",", skiprows=1)
x = data[:,0]
U = data[:,1:]

t_labels = open("wave_variant7.csv").readline().strip().split(',')[1:]
t = np.array([float(l.split('=')[1]) for l in t_labels])

X, T = np.meshgrid(x, t, indexing='ij')

fig = plt.figure()
ax = fig.add_subplot(111, projection='3d')
ax.plot_surface(X, T, U, cmap='viridis', edgecolor='none')
ax.set_xlabel('x')
ax.set_ylabel('t')
ax.set_zlabel('u(x,t)')
ax.set_title('3D-поверхность волнового решения')
plt.show()
