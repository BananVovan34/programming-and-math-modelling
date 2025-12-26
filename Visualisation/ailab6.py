import numpy as np
import matplotlib.pyplot as plt

def generate_clusters(n_points=30):
    cluster1 = np.random.normal(loc=[2, 2], scale=0.5, size=(n_points, 2))
    cluster2 = np.random.normal(loc=[-2, -2], scale=0.5, size=(n_points, 2))

    X = np.vstack([cluster1, cluster2])
    y_true = np.array([0] * n_points + [1] * n_points)

    return X, y_true

def initialize_weights():
    return np.random.uniform(-1, 1, size=(2, 2))

def get_winner(x, w):
    nets = np.dot(w, x)
    return np.argmax(nets)

def kohonen_update(w, x, winner, alpha):
    w[winner] = w[winner] + alpha * (x - w[winner])
    return w

def train_kohonen(X, epochs=50):
    w = initialize_weights()
    error_history = []

    for epoch in range(epochs):
        np.random.shuffle(X)

        errors = 0
        alpha = (50 - epoch) / 100

        for x in X:
            winner = get_winner(x, w)
            old_w = w.copy()

            w = kohonen_update(w, x, winner, alpha)

            errors += np.linalg.norm(w[winner] - old_w[winner])

        error_history.append(errors)
        print(f"Эпоха {epoch}: ошибка = {errors:.4f}, α = {alpha:.2f}")

    return w, error_history

def classify_points(X, w):
    return np.array([get_winner(x, w) for x in X])

def plot_results(X, labels, w):
    plt.figure(figsize=(8, 6))

    plt.scatter(X[labels == 0, 0], X[labels == 0, 1], c='red', label='Кластер 1')
    plt.scatter(X[labels == 1, 0], X[labels == 1, 1], c='blue', label='Кластер 2')

    plt.scatter(w[0, 0], w[0, 1], c='black', marker='x', s=180, label='Вес нейрона 1')
    plt.scatter(w[1, 0], w[1, 1], c='green', marker='x', s=180, label='Вес нейрона 2')

    plt.title("Результат кластеризации")
    plt.grid(True)
    plt.legend()
    plt.show()


def plot_error(history):
    plt.figure(figsize=(8, 4))
    plt.plot(history)
    plt.title("Ошибка обучения сети Кохонена")
    plt.xlabel("Эпоха")
    plt.ylabel("Ошибка")
    plt.grid(True)
    plt.show()

def test_kohonen_clustered(w, n_points=20, visualize=True):
    test_cluster1 = np.random.normal(loc=[2, 2], scale=0.5, size=(n_points, 2))
    test_cluster2 = np.random.normal(loc=[-2, -2], scale=0.5, size=(n_points, 2))

    X_test = np.vstack([test_cluster1, test_cluster2])
    y_true = np.array([0] * n_points + [1] * n_points)

    print("X\tY\t-> Предсказано (реальное)")

    predicted = []

    for i, p in enumerate(X_test):
        pred = get_winner(p, w)
        predicted.append(pred)

        real = y_true[i]
        status = "✓" if pred == real else "✗"

        print(f"{p[0]:6.3f}\t{p[1]:6.3f}\t-> {pred} ({real}) {status}")

    predicted = np.array(predicted)
    accuracy = np.mean(predicted == y_true) * 100

    print(f"\nТочность: {accuracy:.1f}%")

    if visualize:
        plt.figure(figsize=(8, 6))

        for i, p in enumerate(X_test):
            marker = "o" if predicted[i] == y_true[i] else "x"
            color = "red" if y_true[i] == 0 else "blue"
            size = 90 if marker == "o" else 150

            plt.scatter(p[0], p[1], c=color, marker=marker, s=size)

        plt.scatter(w[0, 0], w[0, 1], c='black', marker='x', s=200, label="Нейрон 1")
        plt.scatter(w[1, 0], w[1, 1], c='green', marker='x', s=200, label="Нейрон 2")

        plt.title("Тестирование сети Кохонена")
        plt.grid(True)
        plt.legend()
        plt.show()

    return accuracy

def main():
    X, y_true = generate_clusters()
    w, history = train_kohonen(X)

    train_labels = classify_points(X, w)

    print("\nФинальные веса нейронов:\n", w)

    plot_results(X, train_labels, w)
    plot_error(history)

    test_kohonen_clustered(w)

main()
