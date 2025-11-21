import matplotlib.pyplot as plt
import numpy as np

data = np.loadtxt("wave_variant7.csv", delimiter=",", skiprows=1)
x = data[:,0]
U = data[:,1:]
t_labels = open("wave_variant7.csv").readline().strip().split(',')[1:]
t = [float(l.split('=')[1]) for l in t_labels]

energy = (U**2).mean(axis=0)
plt.plot(t, energy)
plt.xlabel("t")
plt.ylabel("Средняя энергия")
plt.title("Изменение энергии волнового процесса во времени")
plt.show()
