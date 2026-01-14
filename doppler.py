import marimo

__generated_with = "0.19.2"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import numpy as np
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    return Rectangle, mo, np, plt


@app.cell
def _(mo):
    mo.md(r"""
    # Relativistic Doppler Effect Visualization

    $$\omega' = \gamma \omega_0 (1 + \beta \cos\theta)$$
    """)
    return


@app.cell
def _(mo):
    velocity_slider = mo.ui.slider(
        start=90.0, stop=99.9999, step=0.0001, value=99.99,
        label="Electron velocity (% of c)", show_value=True,
    )
    omega0_slider = mo.ui.slider(
        start=12.0, stop=18.0, step=0.1, value=15.0,
        label="log₁₀(ω₀) [rad/s]", show_value=True,
    )
    mo.vstack([
        mo.md("### Parameters"),
        mo.hstack([velocity_slider, omega0_slider], justify="start", gap=2),
    ])
    return omega0_slider, velocity_slider


@app.cell
def _(Rectangle, np, omega0_slider, plt, velocity_slider):
    # Constants
    c = 3.0e8
    hbar = 1.055e-34
    eV_J = 1.602e-19

    # Calculate parameters
    beta = velocity_slider.value / 100.0
    gamma = 1.0 / np.sqrt(1.0 - beta**2)
    omega0 = 10.0 ** omega0_slider.value
    lambda0 = 2.0 * np.pi * c / omega0
    beaming_angle_deg = np.degrees(1.0 / gamma)
    freq_ratio = 4.0 * gamma**2

    # Key frequencies
    omega_forward = gamma * omega0 * (1.0 + beta)
    omega_perp = gamma * omega0
    omega_backward = gamma * omega0 * (1.0 - beta)

    # Wavelengths
    lambda_forward = 2.0 * np.pi * c / omega_forward
    lambda_perp = 2.0 * np.pi * c / omega_perp
    lambda_backward = 2.0 * np.pi * c / omega_backward

    # Energies
    E_forward = hbar * omega_forward / eV_J
    E_perp = hbar * omega_perp / eV_J
    E_backward = hbar * omega_backward / eV_J

    # Create plot
    fig, ax = plt.subplots(figsize=(12, 7))
    theta = np.linspace(0, np.pi, 500)
    omega_prime = gamma * omega0 * (1.0 + beta * np.cos(theta))

    # Spectrum regions
    spectrum_regions = [
        ("Radio", 1e0, 6e9, "#8B4513", 0.3),
        ("Microwave", 6e9, 2e12, "#FF8C00", 0.3),
        ("Infrared", 2e12, 2.4e15, "#DC143C", 0.25),
        ("Visible", 2.4e15, 5e15, "#32CD32", 0.35),
        ("UV", 5e15, 6e16, "#9370DB", 0.25),
        ("Soft X-ray", 6e16, 6e18, "#4169E1", 0.25),
        ("Hard X-ray", 6e18, 6e20, "#00008B", 0.3),
        ("Gamma", 6e20, 1e25, "#000000", 0.2),
    ]

    omega_min_plot = omega_prime.min() * 0.3
    omega_max_plot = omega_prime.max() * 3.0

    for name, omin, omax, color, alpha in spectrum_regions:
        if omax > omega_min_plot and omin < omega_max_plot:
            y_bot = max(omin, omega_min_plot * 0.1)
            y_top = min(omax, omega_max_plot * 10)
            rect = Rectangle((0, y_bot), np.pi, y_top - y_bot,
                              facecolor=color, alpha=alpha, edgecolor="none")
            ax.add_patch(rect)
            y_cen = np.sqrt(y_bot * y_top)
            if omega_min_plot < y_cen < omega_max_plot:
                ax.text(np.pi * 1.02, y_cen, name, fontsize=9, va="center",
                        ha="left", color=color, fontweight="bold")

    ax.semilogy(theta, omega_prime, "w-", linewidth=3.5)
    ax.semilogy(theta, omega_prime, "c-", linewidth=2)

    ax.plot(0, omega_forward, "ro", markersize=10, zorder=5)
    ax.text(0.08, omega_forward, "2γω₀", fontsize=10, va="center", color="red")
    ax.plot(np.pi/2, omega_perp, "go", markersize=10, zorder=5)
    ax.text(np.pi/2 + 0.08, omega_perp, "γω₀", fontsize=10, va="center", color="green")
    ax.plot(np.pi, omega_backward, "bo", markersize=10, zorder=5)
    ax.text(np.pi - 0.08, omega_backward * 0.6, "ω₀/2γ", fontsize=10, va="top", ha="right", color="blue")

    ax.axhline(y=omega0, color="yellow", linestyle="--", linewidth=1.5, alpha=0.8)
    ax.text(0.05, omega0 * 1.3, "ω₀", fontsize=10, color="yellow", fontweight="bold")

    ax.set_xlim(0, np.pi)
    ax.set_ylim(omega_min_plot, omega_max_plot)
    ax.set_xticks([0, np.pi/4, np.pi/2, 3*np.pi/4, np.pi])
    ax.set_xticklabels(["0", "π/4", "π/2", "3π/4", "π"])
    ax.set_xlabel("θ", fontsize=12)
    ax.set_ylabel("ω'", fontsize=12)
    ax.set_title(f"Doppler Effect  (β={beta:.6f}, γ={gamma:.1f})", fontsize=14)
    ax.grid(True, alpha=0.3, which="both")
    plt.tight_layout()

    results = dict(
        beta=beta, gamma=gamma, omega0=omega0, lambda0=lambda0,
        beaming_angle_deg=beaming_angle_deg, freq_ratio=freq_ratio,
        omega_forward=omega_forward, omega_perp=omega_perp, omega_backward=omega_backward,
        lambda_forward=lambda_forward, lambda_perp=lambda_perp, lambda_backward=lambda_backward,
        E_forward=E_forward, E_perp=E_perp, E_backward=E_backward,
    )
    fig
    return (results,)


@app.cell
def _(mo, results):
    def fmt_wl(wl):
            if wl < 1e-12: return f"{wl*1e15:.2f} fm"
            if wl < 1e-9: return f"{wl*1e12:.2f} pm"
            if wl < 1e-6: return f"{wl*1e9:.2f} nm"
            if wl < 1e-3: return f"{wl*1e6:.2f} μm"
            if wl < 1: return f"{wl*1e3:.2f} mm"

    def fmt_E(E):
        if E < 1e-3: return f"{E*1e6:.2f} μeV"
        if E < 1: return f"{E*1e3:.2f} meV"
        if E < 1000: return f"{E:.2f} eV"
        if E < 1e6: return f"{E/1e3:.2f} keV"

    r = results
    mo.md(f"""
    ### Calculated Values

    | Parameter | Value |
    |:---|:---|
    | β = v/c | {r['beta']:.8f} |
    | γ (Lorentz factor) | {r['gamma']:.1f} |
    | ω₀ (rest frame) | {r['omega0']:.2e} rad/s |
    | λ₀ (rest frame) | {fmt_wl(r['lambda0'])} |
    | Beaming angle (1/γ) | {r['beaming_angle_deg']:.4f}° |
    | Frequency ratio (4γ²) | {r['freq_ratio']:.2e} |

    ### Observed Radiation at Key Angles

    | Direction | θ | ω' [rad/s] | λ' | Energy |
    |:---|:---|:---|:---|:---|
    | Forward | 0 | {r['omega_forward']:.2e} | {fmt_wl(r['lambda_forward'])} | {fmt_E(r['E_forward'])} |
    | Perpendicular | π/2 | {r['omega_perp']:.2e} | {fmt_wl(r['lambda_perp'])} | {fmt_E(r['E_perp'])} |
    | Backward | π | {r['omega_backward']:.2e} | {fmt_wl(r['lambda_backward'])} | {fmt_E(r['E_backward'])} |

    ---
    ### Typical Facility Parameters

    | Facility | Energy | γ | Critical Energy |
    |:---|:---|:---|:---|
    | KEK PF | 2.5 GeV | ~4,900 | 4.2 keV |
    | SPring-8 | 8 GeV | ~15,700 | 28.9 keV |

    Try β = 99.9999% (γ ≈ 707) to see hard X-ray region.
        """)
    return


if __name__ == "__main__":
    app.run()
