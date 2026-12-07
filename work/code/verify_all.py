"""Self-contained symbolic and numerical verification suite for:
Realizability Escape, Fixed-State Gevrey Thresholds, and Minimal Positive
Fluxes for Terminal Quotient Closures of the Vlasov-Poisson System.
"""

from __future__ import annotations

import numpy as np
from scipy.linalg import expm
import sympy as sp


def verify_escape_jets() -> None:
    """Verify four-moment pressure jets and n=6,8,10,12,14 polynomial-square second jets."""
    h, x, eta = sp.symbols("h x eta", real=True, positive=True)
    M0, M1 = sp.Integer(1), sp.Integer(1)
    M2 = 1 + h**2
    M3 = 1 + 3 * h**2 + h * sp.sin(x)
    M4_flux = M3**2 / M2
    dot_M2 = -sp.diff(M3, x)
    dot_M3 = -sp.diff(M4_flux, x)
    ddot_M2_at0 = -sp.diff(dot_M3, x).subs(x, 0)
    assert sp.simplify(dot_M2 + h * sp.cos(x)) == 0
    assert sp.simplify(dot_M3 + 2 * h * sp.cos(x) * (1 + 3 * h**2 + h * sp.sin(x)) / (1 + h**2)) == 0
    assert sp.simplify(ddot_M2_at0 - 2 * h**2 / (1 + h**2)) == 0

    # High-order D_tt(0,0) = -eta for n=6,8,10,12,14
    v = sp.Symbol("v")
    A = 1 - eta * sp.cos(x)
    for n in [6, 8, 10, 12, 14]:
        m = n // 2
        g = v ** (m - 3) * (v**2 - 1)
        g2 = sp.expand(g**2)
        v2g2 = sp.Poly(sp.expand(v**2 * g2), v)
        # Under A(x)*(delta_{-1}+delta_1)/2, even moments = A, odd = 0, but flux sets M_n=0
        L_true = sum(c * (A if deg[0] % 2 == 0 else 0) for deg, c in v2g2.terms())
        L_flux = sum(
            c * (0 if deg[0] == n else (A if deg[0] % 2 == 0 else 0))
            for deg, c in v2g2.terms()
        )
        assert sp.simplify(L_true) == 0
        assert sp.simplify(L_flux + A) == 0
        assert sp.simplify(sp.diff(L_flux, x, 2).subs(x, 0) + eta) == 0
    print("PASS [1/6] Escape jets (n=4 and n=6,8,10,12,14)")


def verify_equality_and_residuals() -> None:
    """Verify two-stream transversality, closed Hankel det, and geometric residuals."""
    E, a, b, u = sp.symbols("E a b u")
    G_t_force = (-E * (a + b)) * (b * u**3) + (b * u) * (-3 * E * b * u**2) - 2 * (b * u**2) * (-2 * E * b * u)
    assert sp.simplify(G_t_force + E * a * b * u**3) == 0

    m0, m1, m2, m3 = sp.symbols("m0 m1 m2 m3")
    H3 = sp.Matrix([[m0, m1, m2], [m1, m2, m3], [m2, m3, m3**2 / m2]])
    G = m1 * m3 - m2**2
    assert sp.simplify(H3.det() + G**2 / m2) == 0

    # Residual formula for j=3,5,7 and h=2,3,4,5
    R, Mjm2 = sp.symbols("R Mjm2")
    for j in [3, 5, 7]:
        for hh in [2, 3, 4, 5]:
            lhs = u**hh * (-(j - 1) * E * Mjm2) + hh * u ** (hh - 1) * (-j * E * R + (j - 1) * E * u * Mjm2)
            res = sp.simplify(lhs + (j - 1 + hh) * E * R * u ** (hh - 1))
            expected = (j - 1) * (hh - 1) * E * u ** (hh - 1) * (u * Mjm2 - R)
            assert sp.simplify(res - expected) == 0

    # Concrete residual at (1,1,3,7), E=1, j=3, h=2
    val = (3 - 1) * (2 - 1) * 1 * sp.Rational(7, 3) * (sp.Rational(7, 3) * 1 - 3)
    assert val == sp.Rational(-28, 9)
    print("PASS [2/6] Two-stream transversality, closed Hankel det & geometric residuals")


def verify_dispersion_symbol() -> None:
    """Verify full Poisson-coupled symbol k^2 h(z) - B(z) for n=2,4,6,8,10."""
    z, k = sp.symbols("z k")
    for n in [2, 4, 6, 8, 10]:
        ms = [sp.Integer(1)] + [sp.Symbol(f"m{i}") for i in range(1, n)]
        uu = ms[n - 1] / ms[n - 2]
        A = sp.zeros(n, n)
        for i in range(n - 1):
            A[i, i + 1] = 1
        A[n - 1, n - 2] = -(uu**2)
        A[n - 1, n - 1] = 2 * uu
        bvec = sp.Matrix([0] + [i * ms[i - 1] for i in range(1, n)])
        e0 = sp.Matrix([1] + [0] * (n - 1))
        detM = sp.expand(k**2 * (z * sp.eye(n) - A - (1 / k**2) * bvec * e0.T).det())
        h_poly = sp.expand(z ** (n - 2) * (z - uu) ** 2)
        h_coeffs = sp.Poly(h_poly, z).all_coeffs()[::-1]
        B_poly = sum(
            h_coeffs[ell] * sum(bvec[i] * z ** (ell - 1 - i) for i in range(1, ell))
            for ell in range(2, n + 1)
        )
        assert sp.simplify(detM - (k**2 * h_poly - B_poly)) == 0
        if n == 4:
            B4 = sp.expand(B_poly.subs(ms[3], uu * ms[2]))
            assert sp.simplify(B4 - (z**2 + 2 * (ms[1] - uu) * z + 3 * ms[2] - 4 * uu * ms[1] + uu**2)) == 0
        if n >= 6:
            B0 = sp.expand(B_poly.subs(z, 0).subs(ms[n - 1], uu * ms[n - 2]))
            assert sp.simplify(B0 - ((n - 1) * ms[n - 2] - 2 * uu * (n - 2) * ms[n - 3] + uu**2 * (n - 3) * ms[n - 4])) == 0
    print("PASS [3/6] Full Poisson dispersion symbol for n=2,4,6,8,10")


def verify_conservation_counterexample() -> None:
    """Verify counterexample to Corollary 1 of R26 at c=0, i=2 and true energy balance."""
    x = sp.Symbol("x", real=True)
    E = sp.exp(-((x / 10) ** 4))
    M0 = 1 - sp.diff(E, x)
    mu = E
    # Gaussian with mass M0, mean mu, variance 1:
    M1 = M0 * mu
    M2 = M0 * (mu**2 + 1)
    M3 = M0 * (mu**3 + 3 * mu)
    M4_flux = M3**2 / M2  # n=4 closure
    # Time derivatives from closed PDE at c=0 (E_t = M1):
    Et = M1
    M1t = -sp.diff(M2, x) - E * M0
    M2t = -sp.diff(M3, x) - 2 * E * M1
    U2 = M3 / M2
    Dt = sp.simplify((M2t + 2 * E * Et * M1 + E**2 * M1t).subs(x, 0))
    Fx = sp.simplify(sp.diff(M3 + E**2 * M2 * U2 - 2 * M1 * E, x).subs(x, 0))
    assert Dt == -1 and Fx == 0
    print("PASS [4/6] Field-energy convention counterexample (Dt=-1, Fx=0 at (0,0))")


def verify_positive_flux_and_anchors() -> None:
    """Verify four-moment deficit and six-moment single-anchor rational gap."""
    m0, m1, m2, m3 = sp.symbols("m0 m1 m2 m3")
    Delta = m0 * m2 - m1**2
    F_star = (m2**3 - 2 * m1 * m2 * m3 + m0 * m3**2) / Delta
    G = m1 * m3 - m2**2
    assert sp.simplify(F_star - m3**2 / m2 - G**2 / (m2 * Delta)) == 0
    ex = {m0: 1, m1: 1, m2: 3, m3: 7}
    assert F_star.subs(ex) == 17 and (m3**2 / m2).subs(ex) == sp.Rational(49, 3)

    a, t, v = sp.symbols("a t v")
    mu = {0: 1, 1: 0, 2: 1, 3: 0, 4: 3, 5: 0, 6: 15}
    L_norm = lambda poly: sum(c * mu[deg[0]] for deg, c in sp.Poly(sp.expand(poly), v).terms())
    Za = (v - a) ** 2
    y_opt = sp.simplify(L_norm(v * Za**2) / L_norm(Za**2))
    gap = sp.simplify(L_norm((v - y_opt) ** 2 * Za**2) - 6).subs(a**2, t)
    target = (t**4 + 8 * t**3 + 24 * (t - sp.Rational(3, 4)) ** 2 + sp.Rational(27, 2)) / (t**2 + 6 * t + 3)
    assert sp.simplify(gap - target) == 0
    print("PASS [5/6] Four-moment deficit & six-moment single-anchor rational gap")


def verify_levi_propagator_samples() -> None:
    """Verify n=4 interior Levi tuple (1, 1/2, 1, 1) propagator norms at k=64, 256, 1024."""
    moments = np.array([1.0, 0.5, 1.0, 1.0])
    u = moments[3] / moments[2]
    A = np.array([[0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1], [0, 0, -(u**2), 2 * u]], dtype=float)
    b = np.array([0.0, moments[0], 2 * moments[1], 3 * moments[2]])
    expected = {
        64:   (61.88656271, 10.73260545),
        256:  (386.1759256, 11.03019108),
        1024: (2050.164561, 2.153296288),
    }
    t_gen = 0.35
    t_res = np.pi / np.sqrt(2.0)
    for k, (exp_gen, exp_res) in expected.items():
        Ak = A.copy()
        Ak[:, 0] += b / (k**2)
        G = -1j * k * Ak
        n_gen = np.linalg.norm(expm(t_gen * G), ord=np.inf)
        n_res = np.linalg.norm(expm(t_res * G), ord=np.inf)
        assert abs(n_gen - exp_gen) / exp_gen < 1e-6, (k, n_gen, exp_gen)
        assert abs(n_res - exp_res) / exp_res < 1e-6, (k, n_res, exp_res)
    print("PASS [6/6] Levi propagator infinity-norm samples (k=64, 256, 1024)")


if __name__ == "__main__":
    verify_escape_jets()
    verify_equality_and_residuals()
    verify_dispersion_symbol()
    verify_conservation_counterexample()
    verify_positive_flux_and_anchors()
    verify_levi_propagator_samples()
    print("ALL VERIFICATION CHECKS PASSED.")
