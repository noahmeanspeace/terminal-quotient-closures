"""Deterministic figure generator for V2 Terminal Quotient Closures.

Uses strictly relative paths so the script runs cleanly after cloning the
code repository. Outputs vector PDFs and 300 DPI inspection PNGs into ./figures/.
"""

from __future__ import annotations

from pathlib import Path
import numpy as np
from scipy.linalg import expm
import matplotlib.pyplot as plt

from plot_style import PALETTE, apply_math_style, save_figure

SCRIPT_DIR = Path(__file__).resolve().parent
OUT_DIR = SCRIPT_DIR / "figures"


def gaussian_moments(n: int, mean: float = 0.0, var: float = 1.0) -> np.ndarray:
    """Exact raw moments M_0..M_{n-1} of N(mean, var) via Gauss-Hermite quadrature."""
    deg = n + 4
    nodes, weights = np.polynomial.hermite.hermgauss(deg)
    v = mean + np.sqrt(2.0 * var) * nodes
    w = weights / np.sqrt(np.pi)
    return np.array([np.sum(w * (v ** i)) for i in range(n)], dtype=float)


def phase_matrix(moments: np.ndarray, k: float) -> np.ndarray:
    """Construct the Poisson-coupled phase matrix A_k = A + k^{-2} b e_0^T."""
    n = len(moments)
    u = moments[n - 1] / moments[n - 2]
    A = np.zeros((n, n), dtype=float)
    for i in range(n - 1):
        A[i, i + 1] = 1.0
    A[n - 1, n - 2] = -(u ** 2)
    A[n - 1, n - 1] = 2.0 * u
    b = np.zeros(n, dtype=float)
    for i in range(1, n):
        b[i] = i * moments[i - 1]
    Ak = A.copy()
    Ak[:, 0] += b / (k ** 2)
    return Ak


def max_imag_omega(moments: np.ndarray, k: float) -> float:
    """Compute a_k = max Im(omega) where omega = k * eig(A_k)."""
    eigs = np.linalg.eigvals(phase_matrix(moments, k))
    return float(np.max(np.imag(k * eigs)))


def build_fig1() -> tuple[Path, Path]:
    """Fig. 1: Complex-plane Puiseux splitting & high-frequency Gevrey growth."""
    apply_math_style(width=6.4, height_ratio=0.45)
    fig, (ax1, ax2) = plt.subplots(1, 2, gridspec_kw={"wspace": 0.28})

    # --- Panel (a): Complex z-plane root loci for n=6 translated Gaussian (v0=0.5, var=1) ---
    m6_sep = gaussian_moments(6, mean=0.5, var=1.0)
    u_sep = m6_sep[5] / m6_sep[4]
    B0_sep = 5.0 * m6_sep[4] - 8.0 * u_sep * m6_sep[3] + 3.0 * (u_sep ** 2) * m6_sep[2]
    ks_locus = np.geomspace(1.5, 400.0, 220)
    roots_all = np.array([np.linalg.eigvals(phase_matrix(m6_sep, k)) for k in ks_locus])

    # Plot faint trajectories and highlight selected k values with distinct markers
    for j in range(6):
        ax1.plot(roots_all[:, j].real, roots_all[:, j].imag,
                 color=PALETTE["slate"], alpha=0.35, lw=0.9, zorder=2)

    highlight_ks = [
        (3.0,   "o", PALETTE["red"],    r"$k=3$"),
        (12.0,  "s", PALETTE["ochre"],  r"$k=12$"),
        (60.0,  "^", PALETTE["teal"],   r"$k=60$"),
    ]
    for kv, mk, col, lbl in highlight_ks:
        ev = np.linalg.eigvals(phase_matrix(m6_sep, kv))
        ax1.scatter(ev.real, ev.imag, marker=mk, s=26, color=col,
                    edgecolors="black", linewidths=0.45, zorder=5, label=lbl)

    # Mark principal characteristic speeds r=0 (multiplicity 4) and r=u (multiplicity 2)
    ax1.scatter([0.0, u_sep], [0.0, 0.0], marker="x", s=46, linewidths=1.3,
                color=PALETTE["navy"], zorder=6, label=r"Principal speeds $0,\,u$")

    # Annotate cluster multiplicities cleanly
    ax1.annotate(r"$r=0\;(e_0=4)$" + "\n" + r"$|z|\sim k^{-1/2}$",
                 xy=(0.0, 0.0), xytext=(-1.78, 1.02),
                 fontsize=7.3, color=PALETTE["navy"],
                 arrowprops=dict(arrowstyle="->", lw=0.7, color=PALETTE["navy"]))
    ax1.annotate(r"$r=u\approx$" + f"{u_sep:.2f}" + "\n" + r"$(e_u=2)$",
                 xy=(u_sep, 0.0), xytext=(u_sep - 0.55, -1.35),
                 fontsize=7.3, color=PALETTE["navy"],
                 arrowprops=dict(arrowstyle="->", lw=0.7, color=PALETTE["navy"]))

    ax1.axhline(0.0, color="#999999", lw=0.6, ls="--", zorder=1)
    ax1.axvline(0.0, color="#999999", lw=0.6, ls="--", zorder=1)
    ax1.set_xlim(-2.0, 3.05)
    ax1.set_ylim(-1.65, 1.65)
    ax1.set_xlabel(r"$\mathrm{Re}(z) = \mathrm{Re}(\omega/k)$")
    ax1.set_ylabel(r"$\mathrm{Im}(z) = \mathrm{Im}(\omega/k)$")
    ax1.set_title(r"(a) Complex splitting ($n=6$, $v_0=0.5$, $B(0)>0$)", pad=6)
    ax1.legend(loc="upper right", ncol=1, borderpad=0.35, labelspacing=0.25)

    # --- Panel (b): High-frequency modal growth a_k vs k (log-log) ---
    ks = np.geomspace(4.0, 4096.0, 16)
    ks_line = np.geomspace(4.0, 4096.0, 200)

    configs = [
        {
            "moments": gaussian_moments(8, 0.0, 1.0),
            "sigma": 3.0 / 4.0,
            "beta": (7.0 * 15.0) ** (1.0 / 8.0) * np.sin(np.pi / 4.0),
            "label": r"$n=8,\,u=0\;(\sigma=3/4,\,s_c=4/3)$",
            "color": PALETTE["red"],
            "ls": "-",
            "mk": "o",
        },
        {
            "moments": gaussian_moments(6, 0.0, 1.0),
            "sigma": 2.0 / 3.0,
            "beta": (5.0 * 3.0) ** (1.0 / 6.0) * np.sin(np.pi / 3.0),
            "label": r"$n=6,\,u=0\;(\sigma=2/3,\,s_c=3/2)$",
            "color": PALETTE["navy"],
            "ls": "--",
            "mk": "s",
        },
        {
            "moments": m6_sep,
            "sigma": 1.0 / 2.0,
            "beta": (B0_sep / (u_sep ** 2)) ** (1.0 / 4.0),
            "label": r"$n=6,\,u\neq 0\;(\sigma=1/2,\,s_c=2)$",
            "color": PALETTE["teal"],
            "ls": "-.",
            "mk": "^",
        },
        {
            "moments": gaussian_moments(4, 0.0, 1.0),
            "sigma": 1.0 / 2.0,
            "beta": (3.0) ** (1.0 / 4.0),
            "label": r"$n=4,\,u=0\;(\sigma=1/2,\,s_c=2)$",
            "color": PALETTE["ochre"],
            "ls": ":",
            "mk": "D",
        },
    ]

    for cfg in configs:
        ak_vals = np.array([max_imag_omega(cfg["moments"], kv) for kv in ks])
        asymp = cfg["beta"] * (ks_line ** cfg["sigma"])
        ax2.loglog(ks_line, asymp, ls=cfg["ls"], color=cfg["color"], lw=1.25, zorder=2)
        ax2.loglog(ks, ak_vals, ls="none", marker=cfg["mk"], color=cfg["color"],
                   markerfacecolor="white", markeredgewidth=1.0, markersize=4.3,
                   zorder=4, label=cfg["label"])

    ax2.set_xlim(3.2, 5500.0)
    ax2.set_ylim(1.5, 1.8e3)
    ax2.set_xlabel(r"Fourier wavenumber $k$")
    ax2.set_ylabel(r"Maximal growth rate $a_k = \max_\omega \mathrm{Im}\,\omega$")
    ax2.set_title(r"(b) High-frequency Gevrey scaling $a_k \sim \beta k^\sigma$", pad=6)
    ax2.legend(loc="upper left", borderpad=0.35, labelspacing=0.25)

    return save_figure(fig, OUT_DIR, "fig1_spectrum_gevrey")


def build_fig2() -> tuple[Path, Path]:
    """Fig. 2: Levi interval loss vs. fixed-time cancellation & single-anchor flux deficit."""
    apply_math_style(width=6.4, height_ratio=0.45)
    fig, (ax1, ax2) = plt.subplots(1, 2, gridspec_kw={"wspace": 0.30})

    # --- Panel (a): n=4 interior Levi tuple (1, 1/2, 1, 1), u=1, B(z)=z^2-z+2 ---
    m4_levi = np.array([1.0, 0.5, 1.0, 1.0])
    ks_dense = np.unique(np.concatenate([
        np.geomspace(8.0, 1024.0, 26).round().astype(int),
        np.array([64, 256, 1024]),
    ]))
    t_gen = 0.35
    t_res = np.pi / np.sqrt(2.0)

    norms_gen = []
    norms_res = []
    norms_sup = []
    t_grid = np.linspace(0.0, 1.0, 25)
    for kv in ks_dense:
        Ak = phase_matrix(m4_levi, float(kv))
        G = -1j * float(kv) * Ak
        norms_gen.append(np.linalg.norm(expm(t_gen * G), ord=np.inf))
        norms_res.append(np.linalg.norm(expm(t_res * G), ord=np.inf))
        norms_sup.append(max(np.linalg.norm(expm(tt * G), ord=np.inf) for tt in t_grid))

    norms_gen = np.array(norms_gen)
    norms_res = np.array(norms_res)
    norms_sup = np.array(norms_sup)

    ax1.loglog(ks_dense, norms_sup, "-", color=PALETTE["navy"], lw=1.35,
               label=r"$\sup_{0\le t\le 1}\|S_k(t)\|_\infty$")
    ax1.loglog(ks_dense, norms_gen, "--o", color=PALETTE["red"], lw=1.15,
               markevery=3, markerfacecolor="white", markersize=4.0,
               label=r"Generic $t=0.35$")
    ax1.loglog(ks_dense, norms_res, "-.s", color=PALETTE["teal"], lw=1.15,
               markevery=3, markerfacecolor="white", markersize=3.8,
               label=r"Resonant $t_0=\pi/\sqrt{2}$")

    # Reference slope k^1 (L = 1)
    k_ref = np.array([24.0, 320.0])
    ax1.loglog(k_ref, 0.55 * k_ref, ":", color=PALETTE["slate"], lw=1.0)
    ax1.text(85.0, 19.0, r"$\propto k^1\;(L=1)$", fontsize=7.6,
             color=PALETTE["slate"], rotation=32)

    # Highlight the three audited points k=64, 256, 1024
    for kv in [64, 256, 1024]:
        idx = int(np.where(ks_dense == kv)[0][0])
        ax1.scatter([kv, kv], [norms_gen[idx], norms_res[idx]],
                    s=24, color=[PALETTE["red"], PALETTE["teal"]], zorder=6)

    ax1.set_xlim(6.5, 1400.0)
    ax1.set_ylim(1.2, 1.2e4)
    ax1.set_xlabel(r"Fourier wavenumber $k$")
    ax1.set_ylabel(r"Propagator norm $\|S_k(t)\|_\infty$")
    ax1.set_title(r"(a) Levi loss vs. cancellation ($n=4$, Thm. 6.4)", pad=6)
    ax1.legend(loc="upper left", borderpad=0.35, labelspacing=0.25)

    # --- Panel (b): Single-anchor flux deficit Delta_m(a) for m=2 (n=4) vs m=3 (n=6) ---
    a_grid = np.linspace(-2.8, 3.8, 500)

    # m=2 (n=4): Gaussian (1,1,3,7) -> mean=1, var=2, F_*=17, pi_2(v) = (v-1)^2 - 2
    # Wait: single anchor p(v) = (v-y)(v-a). Minimizing L((p - pi_2)^2) over y:
    # Let Z_a = (v - a). M0=1, M1=1, M2=3, M3=7, M4_true=25, F_*=17, ||pi_2||^2 = 8?
    # Better: compute exact quadratic distance L((p - pi_2)^2) directly from H_2!
    H2 = np.array([[1.0, 1.0], [1.0, 3.0]])
    v2 = np.array([3.0, 7.0])
    alpha2 = -np.linalg.solve(H2, v2)  # pi_2(v) = v^2 - 2v - 1 = (v-1)^2 - 2
    # For p(v) = (v - y)(v - a) = v^2 - (a+y)v + ay, c = [ay, -(a+y)]^T
    # Optimal y minimizes (c - alpha2)^T H2 (c - alpha2)
    def delta4_opt(a_val: float) -> float:
        # c(y) = [0, -a] + y * [a, -1]
        c0 = np.array([0.0, -a_val]) - alpha2
        d = np.array([a_val, -1.0])
        y_opt = -float(d @ H2 @ c0) / float(d @ H2 @ d)
        diff = c0 + y_opt * d
        return float(diff @ H2 @ diff)

    d4_vals = np.array([delta4_opt(av) for av in a_grid])

    # m=3 (n=6): Standard normal (1,0,1,0,3,0), F_*=9, exact rational gap (EQ-27)
    t_vals = a_grid ** 2
    d6_vals = (t_vals ** 4 + 8.0 * (t_vals ** 3) + 24.0 * ((t_vals - 0.75) ** 2) + 13.5) / (
        t_vals ** 2 + 6.0 * t_vals + 3.0
    )

    ax2.plot(a_grid, d6_vals, "-", color=PALETTE["navy"], lw=1.45,
             label=r"$n=6$ ($s=1$, standard normal)")
    ax2.plot(a_grid, d4_vals, "--", color=PALETTE["red"], lw=1.35,
             label=r"$n=4$ ($s=1$, Gaussian $(1,1,3,7)$)")

    # Mark exact zeros of n=4 at Gauss nodes 1 +- sqrt(2)
    xi_nodes = np.array([1.0 - np.sqrt(2.0), 1.0 + np.sqrt(2.0)])
    ax2.scatter(xi_nodes, [0.0, 0.0], marker="o", s=34, color=PALETTE["red"],
                edgecolors="black", linewidths=0.5, zorder=6,
                label=r"$n=4$ Gauss nodes $1\pm\sqrt{2}$ ($\Delta=0$)")

    # Mark global minimum of n=6 single-anchor deficit
    idx_min6 = int(np.argmin(d6_vals))
    a_min6 = abs(a_grid[idx_min6])
    val_min6 = d6_vals[idx_min6]
    ax2.scatter([-a_min6, a_min6], [val_min6, val_min6], marker="D", s=28,
                color=PALETTE["navy"], edgecolors="white", linewidths=0.5, zorder=6)
    ax2.annotate(rf"$\min\,\Delta_6 \approx {val_min6:.2f} > 0$",
                 xy=(a_min6, val_min6), xytext=(1.25, 11.2),
                 fontsize=7.4, color=PALETTE["navy"],
                 arrowprops=dict(arrowstyle="->", lw=0.75, color=PALETTE["navy"]))

    ax2.axhline(0.0, color="#666666", lw=0.7, ls=":")
    ax2.set_xlim(-2.6, 3.6)
    ax2.set_ylim(-0.6, 18.5)
    ax2.set_xlabel(r"Velocity-frame anchor shift $a$")
    ax2.set_ylabel(r"Single-anchor flux deficit $F_* - \max_y D(p)$")
    ax2.set_title(r"(b) Single-anchor flux deficit: $n=4$ vs. $n=6$", pad=6)
    ax2.legend(loc="upper left", borderpad=0.35, labelspacing=0.25)

    return save_figure(fig, OUT_DIR, "fig2_levi_and_anchors")


def main() -> None:
    p1_pdf, p1_png = build_fig1()
    p2_pdf, p2_png = build_fig2()
    print(f"Generated: {p1_pdf.name}, {p1_png.name}")
    print(f"Generated: {p2_pdf.name}, {p2_png.name}")


if __name__ == "__main__":
    main()
