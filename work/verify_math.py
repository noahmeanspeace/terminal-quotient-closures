import sympy as sp

print("SymPy version:", sp.__version__)

# 1. Verify EQ-A01 (four-moment pressure jet and 4th central moment)
h, x = sp.symbols('h x', real=True, positive=True)
M0 = sp.Integer(1)
M1 = sp.Integer(1)
M2 = 1 + h**2
M3 = 1 + 3*h**2 + h*sp.sin(x)
M4_flux = M3**2 / M2
dot_M0 = -sp.diff(M1, x)
dot_M1 = -sp.diff(M2, x)
dot_M2 = -sp.diff(M3, x)
dot_M3 = -sp.diff(M4_flux, x)
ddot_M2_at0 = -sp.diff(dot_M3, x).subs(x, 0)
assert sp.simplify(dot_M0) == 0
assert sp.simplify(dot_M1) == 0
assert sp.simplify(dot_M2 + h*sp.cos(x)) == 0
assert sp.simplify(dot_M3 + 2*h*sp.cos(x)*(1 + 3*h**2 + h*sp.sin(x))/(1+h**2)) == 0
assert sp.simplify(ddot_M2_at0 - 2*h**2/(1+h**2)) == 0
print("PASS EQ-A01 jets")

# 2. Verify EQ-A02 (two-stream G_t and geometric continuation residual)
E, a, b, u = sp.symbols('E a b u')
G_t_force = (-E*(a+b))*(b*u**3) + (b*u)*(-3*E*b*u**2) - 2*(b*u**2)*(-2*E*b*u)
assert sp.simplify(G_t_force + E*a*b*u**3) == 0
print("PASS EQ-A02 G_t force")

# 3. Verify EQ-07 closed four-moment Hankel determinant
m0, m1, m2, m3 = sp.symbols('m0 m1 m2 m3')
H3 = sp.Matrix([[m0, m1, m2], [m1, m2, m3], [m2, m3, m3**2/m2]])
G = m1*m3 - m2**2
assert sp.simplify(H3.det() + G**2/m2) == 0
print("PASS EQ-07 closed Hankel det")

# 4. Verify EQ-26 four-moment deficit & (1,1,3,7) example
Delta = m0*m2 - m1**2
F_star = (m2**3 - 2*m1*m2*m3 + m0*m3**2) / Delta
assert sp.simplify(F_star - m3**2/m2 - G**2/(m2*Delta)) == 0
ex = {m0: 1, m1: 1, m2: 3, m3: 7}
assert F_star.subs(ex) == 17
assert (m3**2/m2).subs(ex) == sp.Rational(49, 3)
print("PASS EQ-26 & (1,1,3,7)")

# 5. Verify EQ-27 & EQ-A04 six-moment standard normal gap
aa, t = sp.symbols('aa t')
# Standard normal moments: 1, 0, 1, 0, 3, 0, 15
mu = {0: 1, 1: 0, 2: 1, 3: 0, 4: 3, 5: 0, 6: 15}
v = sp.Symbol('v')
def L_norm(poly):
    p = sp.Poly(sp.expand(poly), v)
    return sum(c * mu[deg[0]] for deg, c in p.terms())

Za = (v - aa)**2
LZ2 = sp.simplify(L_norm(Za**2))
LvZ2 = sp.simplify(L_norm(v * Za**2))
Lv2Z2 = sp.simplify(L_norm(v**2 * Za**2))
assert sp.simplify(LZ2 - (aa**4 + 6*aa**2 + 3)) == 0
assert sp.simplify(LvZ2 - (-12*aa - 4*aa**3)) == 0
assert sp.simplify(Lv2Z2 - (15 + 18*aa**2 + aa**4)) == 0
y_opt = LvZ2 / LZ2
pi3 = v**3 - 3*v
assert L_norm(pi3**2) == 6
gap = sp.simplify(L_norm((v - y_opt)**2 * Za**2) - 6)
gap_t = sp.simplify(gap.subs(aa**2, t))
target = (t**4 + 8*t**3 + 24*(t - sp.Rational(3,4))**2 + sp.Rational(27,2)) / (t**2 + 6*t + 3)
assert sp.simplify(gap_t - target) == 0
print("PASS EQ-27 & EQ-A04")

# 6. Verify EQ-09, EQ-11, EQ-23, EQ-21
z = sp.Symbol('z')
for n in [4, 6, 8]:
    ms = [sp.Integer(1)] + [sp.Symbol(f'm{i}') for i in range(1, n)]
    uu = ms[n-1] / ms[n-2]
    A = sp.zeros(n, n)
    for i in range(n-1):
        A[i, i+1] = 1
    A[n-1, n-2] = -uu**2
    A[n-1, n-1] = 2*uu
    bvec = sp.Matrix([0] + [i*ms[i-1] for i in range(1, n)])
    e0 = sp.Matrix([1] + [0]*(n-1))
    k = sp.Symbol('k')
    M = z*sp.eye(n) - A - (1/k**2)*bvec*e0.T
    detM = sp.expand(k**2 * M.det())
    h_poly = sp.expand(z**(n-2)*(z-uu)**2)
    h_coeffs = sp.Poly(h_poly, z).all_coeffs()[::-1] # index = power
    B_poly = sum(h_coeffs[ell] * sum(bvec[i]*z**(ell-1-i) for i in range(1, ell)) for ell in range(2, n+1))
    assert sp.simplify(detM - (k**2*h_poly - B_poly)) == 0
    if n == 4:
        B4 = sp.expand(B_poly.subs(ms[3], uu*ms[2]))
        B4_ref = z**2 + 2*(ms[1]-uu)*z + 3*ms[2] - 4*uu*ms[1] + uu**2
        assert sp.simplify(B4 - B4_ref) == 0
    if n >= 6:
        B0 = sp.expand(B_poly.subs(z, 0).subs(ms[n-1], uu*ms[n-2]))
        B0_ref = (n-1)*ms[n-2] - 2*uu*(n-2)*ms[n-3] + uu**2*(n-3)*ms[n-4]
        assert sp.simplify(B0 - B0_ref) == 0
print("PASS EQ-09, EQ-11, EQ-23 for n=4,6,8")
