import marimo

__generated_with = "0.19.2"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import numpy as np
    import matplotlib.pyplot as plt
    return mo, np, plt


@app.cell
def _(mo):
    # インタラクティブなスライダーの作成
    speed_slider = mo.ui.slider(
        start=0.1,
        stop=0.9999,
        step=0.01,
        value=0.9,
        label="電子の速度 (β = v/c)",
        show_value=True
    )

    # 緯度方向の分割数
    n_theta_slider = mo.ui.slider(
        start=4,
        stop=20,
        step=1,
        value=8,
        label="緯度方向の分割数",
        show_value=True
    )

    # 経度方向の分割数
    n_phi_slider = mo.ui.slider(
        start=4,
        stop=24,
        step=1,
        value=12,
        label="経度方向の分割数",
        show_value=True
    )

    mo.vstack([
        mo.md("## パラメータ設定"),
        speed_slider,
        n_theta_slider,
        n_phi_slider
    ])
    return n_phi_slider, n_theta_slider, speed_slider


@app.cell
def _(n_phi_slider, n_theta_slider, np, plt, speed_slider):
    # パラメータの取得
    beta = speed_slider.value
    n_theta = n_theta_slider.value
    n_phi = n_phi_slider.value

    # ローレンツ因子の計算
    gamma = 1.0 / np.sqrt(1.0 - beta**2)
    beaming_angle = 1.0 / gamma

    # 球面上の点を生成（単純な緯度・経度分割）
    theta_vals = np.linspace(0, np.pi, n_theta + 2)[1:-1]  # 0とπを除外
    phi_vals = np.linspace(0, 2 * np.pi, n_phi + 1)[:-1]   # 2πを除外（0と重複）

    # 全ての組み合わせを生成
    theta_grid, phi_grid = np.meshgrid(theta_vals, phi_vals)
    theta_flat = theta_grid.flatten()
    phi_flat = phi_grid.flatten()

    # 電子静止系での方向ベクトル（x軸が進行方向）
    x_electron = np.cos(theta_flat)
    y_electron = np.sin(theta_flat) * np.cos(phi_flat)
    z_electron = np.sin(theta_flat) * np.sin(phi_flat)

    # 光行差の公式で観測者系での角度を計算
    cos_theta_prime = (np.cos(theta_flat) + beta) / (1.0 + beta * np.cos(theta_flat))
    cos_theta_prime = np.clip(cos_theta_prime, -1.0, 1.0)
    theta_observer = np.arccos(cos_theta_prime)

    # 観測者系での方向ベクトル（φは不変）
    x_observer = np.cos(theta_observer)
    y_observer = np.sin(theta_observer) * np.cos(phi_flat)
    z_observer = np.sin(theta_observer) * np.sin(phi_flat)

    # 3Dプロットの作成
    fig = plt.figure(figsize=(10, 9))
    ax = fig.add_subplot(111, projection='3d')

    # 矢印の長さ
    arrow_len = 1.0
    n_arrows = len(theta_flat)

    # 電子静止系の矢印（赤）
    for i in range(n_arrows):
        ax.quiver(
            0, 0, 0,
            x_electron[i] * arrow_len,
            y_electron[i] * arrow_len,
            z_electron[i] * arrow_len,
            color='red',
            alpha=0.6,
            arrow_length_ratio=0.12,
            linewidth=1.2
        )

    # 観測者系の矢印（青）
    for i in range(n_arrows):
        ax.quiver(
            0, 0, 0,
            x_observer[i] * arrow_len,
            y_observer[i] * arrow_len,
            z_observer[i] * arrow_len,
            color='blue',
            alpha=0.7,
            arrow_length_ratio=0.12,
            linewidth=1.2
        )

    # 進行方向を示す太い矢印（黒）
    ax.quiver(0, 0, 0, 1.4, 0, 0, color='black', arrow_length_ratio=0.08, linewidth=3)
    ax.text(1.5, 0, 0, 'v', fontsize=10, ha='left')

    # ビーミング角度（1/γ）を示す円錐の輪郭（緑）
    # cone_t = np.linspace(0, 2 * np.pi, 50)
    # cone_r = np.sin(beaming_angle)
    # cone_x = np.cos(beaming_angle) * np.ones_like(cone_t)
    # cone_y = cone_r * np.cos(cone_t)
    # cone_z = cone_r * np.sin(cone_t)
    # ax.plot(cone_x, cone_y, cone_z, 'g-', linewidth=2.5)

    # 参照用の単位球（ワイヤーフレーム）
    u_sphere = np.linspace(0, 2 * np.pi, 30)
    v_sphere = np.linspace(0, np.pi, 20)
    x_sphere = np.outer(np.cos(u_sphere), np.sin(v_sphere))
    y_sphere = np.outer(np.sin(u_sphere), np.sin(v_sphere))
    z_sphere = np.outer(np.ones(np.size(u_sphere)), np.cos(v_sphere))
    ax.plot_wireframe(x_sphere, y_sphere, z_sphere, color='lightgray', alpha=0.15, linewidth=0.3)

    # 軸の設定
    ax.set_xlim([-1.3, 1.6])
    ax.set_ylim([-1.3, 1.3])
    ax.set_zlim([-1.3, 1.3])
    ax.set_xlabel('X')
    ax.set_ylabel('Y')
    ax.set_zlabel('Z')

    # タイトル（速度パラメータのみ）
    speed_percent = beta * 100
    ax.set_title(
        f'v = {speed_percent:.1f}% c,  β = {beta:.4f},  γ = {gamma:.2f}',
        fontsize=12, fontweight='bold', pad=10
    )

    # 凡例用のダミープロット
    ax.plot([], [], 'r-', linewidth=3, label='Electron')
    ax.plot([], [], 'b-', linewidth=3, label='Observer')
    # ax.plot([], [], 'g-', linewidth=2.5, label='Beaming angle 1/γ (green)')
    ax.legend(loc='upper left', fontsize=9)

    plt.tight_layout()

    fig
    return beaming_angle, beta, gamma


@app.cell
def _(beaming_angle, beta, gamma, mo, np):
    mo.md(f"""
    ## 可視化の説明

    このグラフは、相対論的ビーミング効果を視覚的に示しています。

    **色の意味**
    - **赤い矢印**：電子静止系（K系）での光の放射方向
    - **青い矢印**：観測者系（K'系）から見た同じ光の放射方向
    - **緑の円**：ビーミング角 1/γ

    **現在のパラメータ**
    | パラメータ | 値 |
    |:---|:---|
    | 電子速度 β = v/c | {beta:.6f} |
    | 電子速度 | {beta * 100:.4f}% c |
    | ローレンツ因子 γ | {gamma:.4f} |
    | ビーミング角 1/γ | {np.degrees(beaming_angle):.4f}° ({beaming_angle:.6f} rad) |

    **光行差の公式**
    $$\\cos\\theta' = \\frac{{\\cos\\theta + \\beta}}{{1 + \\beta\\cos\\theta}}$$
    """)
    return


@app.cell
def _(mo):
    mo.md("""
    ## 使い方

    1. **電子の速度スライダー**でβの値を変更
    2. **分割数スライダー**で矢印の密度を調整
    3. 3Dプロットはマウスでドラッグして回転可能
    """)
    return


if __name__ == "__main__":
    app.run()
