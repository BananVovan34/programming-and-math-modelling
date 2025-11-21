import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

df = pd.read_csv("wave_variant7.csv")
x = df['x'].values
cols = df.columns[1:]
T = df[cols].values.T

t_values = [float(c.split('=')[-1]) for c in cols]

plt.figure(figsize=(8,6))
plt.imshow(T, aspect='auto', origin='lower', extent=[x.min(), x.max(), min(t_values), max(t_values)], cmap='seismic')
plt.colorbar(label='u(x,t)')
plt.xlabel('x')
plt.ylabel('t')
plt.title('Wave solution (heatmap)')
plt.show()
