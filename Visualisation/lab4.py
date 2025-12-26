import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

initial_sources = [
    {
        'x': 95,
        'y': 95,
        'initial_Q': 300.0,
        'current_Q': 300.0,
        'Q_rate': 36.0,
        'color': 'red',
        'name': 'Западный'
    },
    {
        'x': 105,
        'y': 105,
        'initial_Q': 200.0,
        'current_Q': 200.0,
        'Q_rate': 46.0,
        'color': 'blue',
        'name': 'Центральный'
    }
]


def simulate_diffusion_step(rho_r, rho_b, D, u, v, alpha, sources, dx, dy, dt):
    rho_r_new = rho_r.copy()
    rho_b_new = rho_b.copy()

    rho_r_new[1:-1, 1:-1] = rho_r[1:-1, 1:-1] + dt * (
            -u * (rho_r[1:-1, 2:] - rho_r[1:-1, :-2]) / (2 * dx)
            - v * (rho_r[2:, 1:-1] - rho_r[:-2, 1:-1]) / (2 * dy)
            + D * (
                    (rho_r[1:-1, 2:] - 2 * rho_r[1:-1, 1:-1] + rho_r[1:-1, :-2]) / dx ** 2 +
                    (rho_r[2:, 1:-1] - 2 * rho_r[1:-1, 1:-1] + rho_r[:-2, 1:-1]) / dy ** 2
            )
            - alpha * rho_r[1:-1, 1:-1]
    )

    rho_b_new[1:-1, 1:-1] = rho_b[1:-1, 1:-1] + dt * (
            -u * (rho_b[1:-1, 2:] - rho_b[1:-1, :-2]) / (2 * dx)
            - v * (rho_b[2:, 1:-1] - rho_b[:-2, 1:-1]) / (2 * dy)
            + D * (
                    (rho_b[1:-1, 2:] - 2 * rho_b[1:-1, 1:-1] + rho_b[1:-1, :-2]) / dx ** 2 +
                    (rho_b[2:, 1:-1] - 2 * rho_b[1:-1, 1:-1] + rho_b[:-2, 1:-1]) / dy ** 2
            )
            - alpha * rho_b[1:-1, 1:-1]
    )

    for source in sources:
        Q_release = min(source['Q_rate'] * dt, source['current_Q'])

        if source['color'] == 'red':
            rho_r_new[source['y'], source['x']] += Q_release
        elif source['color'] == 'blue':
            rho_b_new[source['y'], source['x']] += Q_release

        source['current_Q'] -= Q_release
        source['current_Q'] = max(0.0, source['current_Q'])

    rho_r_new[0, :] = rho_r_new[-1, :] = 0
    rho_r_new[:, 0] = rho_r_new[:, -1] = 0
    rho_b_new[0, :] = rho_b_new[-1, :] = 0
    rho_b_new[:, 0] = rho_b_new[:, -1] = 0

    return rho_r_new, rho_b_new


def animate_diffusion(nx=80, ny=80, D=2.0, u=-1.5, v=-1.5,
                      alpha=0.005, frames=500, interval=40, sources_data=initial_sources):
    sources = [s.copy() for s in sources_data]
    dx = dy = 1.0
    dt = min(0.25 * dx ** 2 / D, dx / (abs(u) + abs(v) + 1e-9)) * 0.4

    rho_r = np.zeros((ny, nx))
    rho_b = np.zeros((ny, nx))

    color_array = np.zeros((ny, nx, 4))

    fig, ax = plt.subplots(figsize=(9, 8))

    ax.set_facecolor('#667')

    im = ax.imshow(color_array, origin='lower', animated=True, vmin=0, vmax=1)

    ax.set_title(f"Смешивание и перенос примесей (Ветер: u={u}, v={v})", fontsize=12)
    ax.set_xlabel("X, км")
    ax.set_ylabel("Y, км")

    source_dots = []
    source_texts = []
    for s in sources:
        dot, = ax.plot(s['x'], s['y'], 'o', markersize=8, markeredgecolor='white', color=s['color'])
        text = ax.text(s['x'] + 2, s['y'], '', color='white', fontsize=8,
                       bbox=dict(facecolor='black', alpha=0.5, edgecolor='none', pad=1))
        source_dots.append(dot)
        source_texts.append(text)

    ax.arrow(9, ny - 7, u * 3, v * 3,
             head_width=3, head_length=4,
             fc='black', ec='black', lw=2)

    def update(frame):
        nonlocal rho_r, rho_b

        rho_r, rho_b = simulate_diffusion_step(rho_r, rho_b, D, u, v, alpha, sources, dx, dy, dt)

        norm_max = 1

        norm_r = np.clip(rho_r / norm_max, 0, 1)
        norm_b = np.clip(rho_b / norm_max, 0, 1)

        color_array[:, :, :] = 0

        level_r = np.zeros_like(norm_r)
        level_b = np.zeros_like(norm_b)

        level_r[(norm_r >= 0.1) & (norm_r < 0.3)] = 1
        level_r[(norm_r >= 0.3) & (norm_r < 0.6)] = 2
        level_r[norm_r >= 0.6] = 3

        level_b[(norm_b >= 0.1) & (norm_b < 0.3)] = 1
        level_b[(norm_b >= 0.3) & (norm_b < 0.6)] = 2
        level_b[norm_b >= 0.6] = 3

        for i in range(ny):
            for j in range(nx):
                r_level = level_r[i, j]
                b_level = level_b[i, j]

                if r_level > 0 and b_level > 0:
                    if r_level == 1 and b_level == 1:
                        color_array[i, j, :] = [0.7, 0.2, 0.7, 0.4]
                    elif r_level == 2 and b_level == 1:
                        color_array[i, j, :] = [0.8, 0.1, 0.6, 0.6]
                    elif r_level == 1 and b_level == 2:
                        color_array[i, j, :] = [0.6, 0.1, 0.8, 0.6]
                    elif r_level == 2 and b_level == 2:
                        color_array[i, j, :] = [0.7, 0.0, 0.7, 0.8]
                    elif r_level == 3 or b_level == 3:
                        color_array[i, j, :] = [0.8, 0.0, 0.8, 0.9]

                elif r_level > 0:
                    if r_level == 1:
                        color_array[i, j, :] = [1.0, 0.7, 0.7, 0.4]
                    elif r_level == 2:
                        color_array[i, j, :] = [1.0, 0.4, 0.4, 0.7]
                    elif r_level == 3:
                        color_array[i, j, :] = [1.0, 0.0, 0.0, 0.9]
                elif b_level > 0:
                    if b_level == 1:
                        color_array[i, j, :] = [0.7, 0.7, 1.0, 0.4]
                    elif b_level == 2:
                        color_array[i, j, :] = [0.4, 0.4, 1.0, 0.7]
                    elif b_level == 3:
                        color_array[i, j, :] = [0.0, 0.0, 1.0, 0.9]

        im.set_array(color_array)

        for i, s in enumerate(sources):
            if s['current_Q'] > 0.01:
                source_texts[i].set_text(f"{s['name']}\nЗапас: {s['current_Q']:.1f}")
            else:
                source_texts[i].set_text(f"{s['name']}\nИстощен")
                source_dots[i].set_color('gray')
                source_dots[i].set_markeredgecolor('red')

        return [im] + source_dots + source_texts

    ani = FuncAnimation(fig, update, frames=frames, interval=interval, blit=True)

    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor=(1.0, 0.7, 0.7, 0.6), label='Красный: слабый (0.1-0.3)'),
        Patch(facecolor=(1.0, 0.4, 0.4, 0.8), label='Красный: средний (0.3-0.6)'),
        Patch(facecolor=(1.0, 0.0, 0.0, 0.9), label='Красный: сильный (>0.6)'),
        Patch(facecolor=(0.7, 0.7, 1.0, 0.6), label='Синий: слабый (0.1-0.3)'),
        Patch(facecolor=(0.4, 0.4, 1.0, 0.8), label='Синий: средний (0.3-0.6)'),
        Patch(facecolor=(0.0, 0.0, 1.0, 0.9), label='Синий: сильный (>0.6)'),
        Patch(facecolor=(0.7, 0.2, 0.7, 0.6), label='Смешанный: слабый'),
        Patch(facecolor=(0.7, 0.0, 0.7, 0.9), label='Смешанный: сильный')
    ]
    ax.legend(handles=legend_elements, loc='upper right', fontsize=8)

    plt.tight_layout()
    plt.show()

animate_diffusion(
        nx=200,
        ny=200,
        D=2.0,
        u=-1.5,
        v=-1.5,
        alpha=0.00,
        frames=600,
        interval=30
    )