import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("wave_variant7.csv")
x = df['x']
cols = df.columns[1:]

plt.figure(figsize=(8,5))
for col in cols:
    t = float(col.split('=')[-1])
    plt.plot(x, df[col], label=f"t={t:.2f}")
plt.legend()
plt.xlabel('x')
plt.ylabel('u(x,t)')
plt.grid(True)
plt.show()
