import pandas as pd
import matplotlib.pyplot as plt

# Загружаем CSV
data = pd.read_csv("heat_variant7.csv")

x = data["x"]

# Для всех временных срезов
for col in data.columns[1:]:
    t = col.split("=")[-1]
    plt.plot(x, data[col], label=f"t={float(t):.1f}")

plt.xlabel("x")
plt.ylabel("T(x,t)")
plt.title("Распределение температуры (явная схема)")
plt.legend()
plt.grid(True)
plt.show()
