import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from pathlib import Path

FRAMES = 150

def stem_points(growth):
    t = np.linspace(0, 1, 70)
    z = 3.7 * t * growth
    x = 0.06 * np.sin(2.5 * t) * growth
    y = 0.04 * np.sin(3.2 * t) * growth
    return x, y, z


def make_leaf(angle, growth, length=1.35, width=0.22):
    u = np.linspace(0, 1, 28)
    v = np.linspace(-1, 1, 13)
    U, V = np.meshgrid(u, v)

    L = length * growth
    W = width * growth * np.sin(np.pi * U) ** 0.8

    radial = 0.12 + L * U
    side = W * V

    X = radial * np.cos(angle) - side * np.sin(angle)
    Y = radial * np.sin(angle) + side * np.cos(angle)

    Z = (0.55 + 1.45 * U + 0.12 * np.sin(np.pi * U)) * growth
    Z += 0.10 * (1 - V**2) * np.sin(np.pi * U)

    return X, Y, Z


def make_petal(angle, openness, scale=1.0):
    u = np.linspace(0.015, 1, 38)
    v = np.linspace(-1, 1, 23)
    U, V = np.meshgrid(u, v)

    length = 1.30 * scale * openness

    width = 0.40 * scale * np.sin(np.pi * U) ** 0.72
    width *= (0.78 + 0.22 * U)

    radial = 0.10 + length * U
    side = width * V

    X = radial * np.cos(angle) - side * np.sin(angle)
    Y = radial * np.sin(angle) + side * np.cos(angle)

    Z = 3.72 + 0.48 * U**2
    Z += 0.17 * np.cos(V * np.pi / 2) * np.sin(np.pi * U)
    Z -= 0.24 * U * (1 - openness)

    return X, Y, Z


def add_flower(ax, openness):

    for i in range(6):
        angle = i * np.pi / 3

        X, Y, Z = make_petal(angle, openness)

        ax.plot_surface(
            X, Y, Z,
            color="#fff0f2",
            edgecolor="#f4b7c6",
            linewidth=0.22,
            antialiased=True,
            shade=True,
            alpha=0.98
        )

        # Pink spots on petals
        rng = np.random.default_rng(100 + i)

        count = 34
        u = rng.uniform(0.30, 0.91, count)
        v = rng.uniform(-0.62, 0.62, count)

        width = 0.40 * np.sin(np.pi * u) ** 0.72
        width *= (0.78 + 0.22 * u)

        radial = 0.10 + 1.30 * openness * u
        side = width * v

        xs = radial * np.cos(angle) - side * np.sin(angle)
        ys = radial * np.sin(angle) + side * np.cos(angle)

        zs = 3.72 + 0.48 * u**2
        zs += 0.17 * np.cos(v * np.pi / 2) * np.sin(np.pi * u)

        ax.scatter(
            xs, ys, zs + 0.012,
            s=5,
            c="#d85d83",
            alpha=0.8,
            depthshade=False
        )

    # Flower centre
    ax.scatter(
        [0], [0], [3.79],
        s=42,
        c="#e7a33b"
    )

    # Stamens
    for j in range(5):
        a = j * 2 * np.pi / 5

        x = 0.22 * np.cos(a)
        y = 0.22 * np.sin(a)

        ax.plot(
            [0, x], [0, y], [3.78, 4.03],
            color="#f4d17a",
            lw=1.5
        )

        ax.scatter(
            [x], [y], [4.03],
            s=13,
            c="#e8a33b"
        )


# Main animation

fig = plt.figure(figsize=(8, 9), facecolor="#03040b")

ax = fig.add_subplot(111, projection="3d")

fig.subplots_adjust(
    left=0,
    right=1,
    bottom=0,
    top=1
)


def draw(frame):

    ax.clear()

    ax.set_facecolor("#03040b")

    ax.set_xlim(-2.0, 2.0)
    ax.set_ylim(-2.0, 2.0)
    ax.set_zlim(0, 4.7)

    ax.set_box_aspect((1, 1, 1.25))

    ax.view_init(
        elev=19,
        azim=-48 + frame * 0.10
    )

    ax.set_axis_off()

    t = frame / (FRAMES - 1)

    # Growth stages
    stem_growth = np.clip(t / 0.48, 0, 1)

    leaf_growth = np.clip(
        (t - 0.12) / 0.48, 0, 1
    )

    bloom = np.clip(
        (t - 0.40) / 0.52, 0.035, 1
    )

    # Stem
    sx, sy, sz = stem_points(stem_growth)

    ax.plot(
        sx, sy, sz,
        color="#39894d",
        lw=4.0,
        solid_capstyle="round"
    )

    # Leaves
    if leaf_growth > 0:

        for angle, attach in [
            (0.25, 0.25),
            (2.55, 0.43),
            (4.45, 0.60)
        ]:

            X, Y, Z = make_leaf(
                angle,
                leaf_growth
            )

            Z = Z * 0.75 + attach

            ax.plot_surface(
                X, Y, Z,
                color="#247b3e",
                edgecolor="#58a45e",
                linewidth=0.25,
                antialiased=True,
                shade=True,
                alpha=0.98
            )

    # Green sepals
    if stem_growth > 0.88:

        for i in range(6):

            a = i * np.pi / 3

            x = [0, 0.34 * np.cos(a)]
            y = [0, 0.34 * np.sin(a)]
            z = [3.67, 3.48]

            ax.plot(
                x, y, z,
                color="#3b914c",
                lw=2.0
            )

    # Blooming flower
    if t > 0.39:
        add_flower(ax, bloom)

    return []


animation = FuncAnimation(
    fig,
    draw,
    frames=FRAMES,
    interval=45,
    blit=False
)
animation.save(
    Path(__file__).with_name("flower.gif"),
    writer="pillow",
    fps=30
)


animation.save(
    Path(__file__).with_name("flower.gif"),
    writer="pillow",
    fps=30
)

plt.show()

# animation.save("flower.gif", writer="pillow", fps=30)
# plt.show()
















