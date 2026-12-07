# Realizability Escape, Fixed-State Gevrey Thresholds, and Minimal Positive Fluxes for Terminal Quotient Closures of the Vlasov–Poisson System

Symbolic/numerical verification suite and figure-generation scripts accompanying the manuscript:

> **Realizability Escape, Fixed-State Gevrey Thresholds, and Minimal Positive Fluxes for Terminal Quotient Closures of the Vlasov–Poisson System**  
> Xuhao Yang  
> College of Physics, Sichuan University, Chengdu, China  
> ORCID: [0009-0004-8783-9788](https://orcid.org/0009-0004-8783-9788) · Email: `noahmeanspeace@gmail.com`

## Repository Structure

- `work/code/verify_all.py` — Self-contained symbolic and numerical verification suite covering escape jets, Hankel residual identities, Gevrey thresholds, and minimal positive fluxes.
- `work/code/generate_figures.py` & `work/code/plot_style.py` — Deterministic figure generator outputting vector PDFs (`fig1_spectrum_gevrey.pdf`, `fig2_levi_and_anchors.pdf`) into `work/code/figures/`.
- `work/` — Auxiliary verification scripts (`verify_cf.py`, `verify_math.py`, etc.).

## Setup & Verification

```bash
python -m pip install -r requirements.txt
python work/code/verify_all.py
python work/code/generate_figures.py
```

## License

Released under the [MIT License](LICENSE).

## Citation

```bibtex
@article{yang2026terminalquotientclosures,
  title   = {Realizability Escape, Fixed-State Gevrey Thresholds, and Minimal Positive Fluxes for Terminal Quotient Closures of the Vlasov--Poisson System},
  author  = {Yang, Xuhao},
  journal = {Journal of Statistical Physics},
  year    = {2026}
}
```
