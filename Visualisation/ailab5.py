import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D


def generate_training_data(points_per_octant=50):
    """Генерация обучающей выборки"""
    X_train = []  # [x, y, z]
    y_train = []  # [0,0,0,1,0,0,0,0] 4 октант

    octant_rules = [
        (1, 1, 1),  # Октант 1
        (-1, 1, 1),  # Октант 2
        (-1, -1, 1),  # Октант 3
        (1, -1, 1),  # Октант 4
        (1, 1, -1),  # Октант 5
        (-1, 1, -1),  # Октант 6
        (-1, -1, -1),  # Октант 7
        (1, -1, -1)  # Октант 8
    ]

    for octant_index, (sign_x, sign_y, sign_z) in enumerate(octant_rules):
        for _ in range(points_per_octant):
            x = np.random.uniform(0.1, 0.9) * sign_x
            y = np.random.uniform(0.1, 0.9) * sign_y
            z = np.random.uniform(0.1, 0.9) * sign_z

            target = np.zeros(8)
            target[octant_index] = 1

            X_train.append([x, y, z])
            y_train.append(target)

    return np.array(X_train), np.array(y_train)


def visualize_data(X_train, y_train):
    """Визуализация обучающих данных"""
    fig = plt.figure(figsize=(10, 8))
    ax = fig.add_subplot(111, projection='3d')

    colors = ['r', 'g', 'b', 'c', 'm', 'y', 'k', 'orange']
    for i in range(8):
        mask = (y_train[:, i] == 1)
        ax.scatter(X_train[mask, 0], X_train[mask, 1], X_train[mask, 2],
                   c=colors[i], marker='o', label=f'Octant {i + 1}', s=50, alpha=0.7)

    ax.quiver(-1, 0, 0, 2, 0, 0, color='gray', arrow_length_ratio=0.05, linestyle='--')
    ax.quiver(0, -1, 0, 0, 2, 0, color='gray', arrow_length_ratio=0.05, linestyle='--')
    ax.quiver(0, 0, -1, 0, 0, 2, color='gray', arrow_length_ratio=0.05, linestyle='--')

    ax.set_xlabel('X')
    ax.set_ylabel('Y')
    ax.set_zlabel('Z')
    ax.set_title('Обучающая выборка: точки в 8 октантах')
    ax.legend()
    plt.show()


def initialize_parameters(input_size=3, output_size=8):
    np.random.seed(42)
    weights = np.random.randn(input_size, output_size) * 0.01
    threshold = np.ones(output_size) * 0.5
    return weights, threshold


def perceptron_activation(net, threshold):
    return (net > threshold).astype(int)


def calculate_error(target, output):
    return target - output


def update_weights(weights, input_vector, error, learning_rate):
    for j in range(weights.shape[1]):
        for k in range(weights.shape[0]):
            weights[k, j] += learning_rate * input_vector[k] * error[j]
    return weights


def train_perceptron(X_train, y_train, learning_rate=0.1, num_gens=300):
    weights, threshold = initialize_parameters()
    errors_per_gen = []

    for gen in range(num_gens):
        total_error = 0

        for i in range(len(X_train)):
            input_vector = X_train[i]
            net = np.dot(input_vector, weights)
            output = perceptron_activation(net, threshold)

            target_vector = y_train[i]
            error = calculate_error(target_vector, output)

            weights = update_weights(weights, input_vector, error, learning_rate)

            total_error += np.sum(np.abs(error))

        gen_error = total_error / len(X_train)
        errors_per_gen.append(gen_error)

        if gen % 10 == 0:
            print(f"Поколение {gen}, Средняя ошибка: {gen_error:.4f}")

    print("Обучение завершено!")
    return weights, threshold, errors_per_gen


def plot_training_history(errors_per_gen):
    """Визуализация процесса обучения"""
    plt.figure(figsize=(10, 6))
    plt.plot(range(len(errors_per_gen)), errors_per_gen)
    plt.title('Средняя ошибка на поколение')
    plt.xlabel('Поколение')
    plt.ylabel('Средняя ошибка')
    plt.grid(True)
    plt.show()


def get_true_octant(point):
    x, y, z = point
    if x >= 0 and y >= 0 and z >= 0:
        return 1
    elif x < 0 and y >= 0 and z >= 0:
        return 2
    elif x < 0 and y < 0 and z >= 0:
        return 3
    elif x >= 0 and y < 0 and z >= 0:
        return 4
    elif x >= 0 and y >= 0 and z < 0:
        return 5
    elif x < 0 and y >= 0 and z < 0:
        return 6
    elif x < 0 and y < 0 and z < 0:
        return 7
    elif x >= 0 and y < 0 and z < 0:
        return 8


def predict_octant(point, weights, threshold):
    net = np.dot(point, weights)
    prediction = perceptron_activation(net, threshold)

    if np.sum(prediction) == 1:
        return np.argmax(prediction) + 1
    else:
        return np.argmax(net) + 1


def test_perceptron(weights, threshold, num_test_points=50, visualize=True):
    X_test = np.random.uniform(low=-1, high=1, size=(num_test_points, 3))

    print("Тестирование сети на новых точках:")
    print("X\tY\tZ\t-> Предсказанный октант")

    correct_predictions = 0
    predicted_octants = []
    true_octants = []

    for i, point in enumerate(X_test):
        predicted_octant = predict_octant(point, weights, threshold)

        true_octant = get_true_octant(point)

        predicted_octants.append(predicted_octant)
        true_octants.append(true_octant)

        status = "✓" if predicted_octant == true_octant else "✗"
        if predicted_octant == true_octant:
            correct_predictions += 1

        x, y, z = point
        print(f"{x:6.3f}\t{y:6.3f}\t{z:6.3f}\t-> {predicted_octant} (Истинный: {true_octant}) {status}")

    accuracy = correct_predictions / num_test_points * 100
    print(f"\nТочность на тестовых данных: {correct_predictions}/{num_test_points} = {accuracy:.1f}%")

    if visualize:
        fig = plt.figure(figsize=(10, 8))
        ax = fig.add_subplot(111, projection="3d")

        colors = ['r', 'g', 'b', 'c', 'm', 'y', 'k', 'orange']

        for i, point in enumerate(X_test):
            x, y, z = point
            pred = predicted_octants[i]
            true = true_octants[i]

            marker = "o" if pred == true else "x"
            size = 60 if pred == true else 100
            ax.scatter(x, y, z, c=colors[pred - 1], marker=marker, s=size, alpha=0.7)

        # оси
        ax.quiver(-1, 0, 0, 2, 0, 0, color='gray', arrow_length_ratio=0.05)
        ax.quiver(0, -1, 0, 0, 2, 0, color='gray', arrow_length_ratio=0.05)
        ax.quiver(0, 0, -1, 0, 0, 2, color='gray', arrow_length_ratio=0.05)

        ax.set_xlabel("X")
        ax.set_ylabel("Y")
        ax.set_zlabel("Z")
        ax.set_title("Результаты тестирования персептрона")
        plt.show()

    return accuracy


def print_weights(weights, threshold):
    """Вывод обученных весов и порогов"""
    print("\nОбученные веса:")
    print("Нейрон\t\tw_x\t\tw_y\t\tw_z\t\tПорог θ")
    for i in range(8):
        print(f"{i + 1}\t\t{weights[0, i]:.6f}\t{weights[1, i]:.6f}\t{weights[2, i]:.6f}\t{threshold[i]:.1f}")


def main():
    """Основная функция"""
    X_train, y_train = generate_training_data(points_per_octant=50)
    visualize_data(X_train, y_train)
    weights, threshold, errors_history = train_perceptron(X_train, y_train)
    plot_training_history(errors_history)
    test_accuracy = test_perceptron(weights, threshold)
    print_weights(weights, threshold)

    return weights, threshold, test_accuracy


if __name__ == "__main__":
    weights, threshold, accuracy = main()