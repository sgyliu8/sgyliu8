"""Tilting-pad journal bearing: film, pressure and temperature of every pad.

Reynolds' equation on each pad (finite width, turbulent where the film is thick and fast), an energy balance along the film,
hot oil carried over from pad to pad. The shaft finds the place where the films carry the load; every pad finds the tilt at
which its button feels no moment. Pads are stiff, and the film breaks where the pressure would fall below zero.
All pads and several tilts are solved at once, so one case takes about a second.
"""
import json, sys
import numpy as np

RAD = np.pi / 180


class Bearing:
    def __init__(self, d=.450, width=.315, arc=56., pivot=.60, pads=5, gap=1.5e-3, preload=.25, load=400e3, supply=50., carry=.90, first=None, vg=32., thick=.065, flow=5.2e-3, bath=1., soft_seat=.5, n=49, m=8):
        self.R, self.B, self.arc, self.pivot, self.load, self.supply, self.carry, self.pads = d / 2, width, arc * RAD, pivot, load, supply, carry, pads; self.soft_seat = soft_seat; self.thick, self.flow, self.bath, self.bow = thick, flow, bath, 0.
        self.Cb = gap * d / 2; self.Cp = self.Cb / (1 - preload)                                  # clearance of the bearing and of a pad, on the radius
        self.at = ((180 / pads if first is None else first) + 360 / pads * np.arange(pads)) * RAD  # buttons, from the bottom, the way the shaft turns; the load falls between two pads
        self.s, self.n, self.m, self.dx, self.dz = np.linspace(0, 1, n), n, m, self.R * self.arc / (n - 1), .5 * width / m
        self.a = (self.s - pivot) * self.arc; self.q = self.at[:, None] + self.a; self.w = np.r_[.5, np.ones(m - 1)]; self.side = np.arange(m) * self.dz
        self.unit = self.Cp / (self.R * self.arc); self.e, self.tilt, self.T = np.array([0., .5 * self.Cb]), np.full(pads, .8 * self.unit), np.full((pads, n), supply + 25.); self.loss = 0.
        # Walther's equation through 32 mm2/s at 40 C and 5.4 at 100 C, moved in proportion for another grade
        x = np.log10(np.array([313.15, 373.15])); y = np.log10(np.log10(np.array([vg, 5.4 * (vg / 32) ** .73]) + .7)); self.wb = (y[0] - y[1]) / (x[1] - x[0]); self.wa = y[0] + self.wb * x[0]

    rho = staticmethod(lambda T: 865 * (1 - .00074 * (T - 15)))
    nu = lambda self, T: (10 ** 10 ** (self.wa - self.wb * np.log10(T + 273.15)) - .7) * 1e-6
    mu = lambda self, T: self.nu(T) * self.rho(T)

    def shape(self, h):
        """The film over the width too: a pad that is hotter at its face than at its back bows in both directions."""
        return h[..., None] + np.reshape(self.bow, (-1, 1, 1)) * (self.side ** 2 + ((self.a * self.R) ** 2)[:, None])

    def soft(self, h, T):
        """Reynolds number of the film and the factors for a turbulent one (Ng and Pan; laminar below 500, full above 1500)."""
        re = self.U * h / self.nu(T); k = np.clip((re - 500) / 1000, 0, 1); return 12 + k * .0136 * re ** .90, 12 + k * .0043 * re ** .96, 1 + k * .0012 * re ** .94

    def film(self, e, tilt):
        """tilt: (tries, pads). A tilt above zero opens the front edge."""
        return self.Cp - (self.Cp - self.Cb) * np.cos(self.a) - e[0] * np.sin(self.q) - e[1] * np.cos(self.q) - self.R * tilt[..., None] * np.sin(self.a)

    def pressure(self, h, T):
        """h: (..., pads, along, across half the width). Block-tridiagonal solution for all pads at once; places with a negative pressure are held at zero."""
        n, m, mu = self.n, self.m, self.mu(T)[..., None]; kx, kz, _ = self.soft(h, T[..., None]); gx, gz = h ** 3 / (kx * mu), h ** 3 / (kz * mu) / self.dz ** 2
        ax = (gx[..., 1:, :] + gx[..., :-1, :]) / 2 / self.dx ** 2; rhs = self.U / 2 * np.gradient(h, self.dx, axis=-2); az = (gz[..., 1:] + gz[..., :-1]) / 2     # between neighbours across the width
        S = np.zeros(h.shape + (m,)); i = np.arange(m - 1); S[..., i, i + 1] = az; S[..., i + 1, i] = az; S[..., 0, 1] *= 2; i = np.arange(m); S[..., i, i] = -S.sum(-1); S[..., m - 1, m - 1] -= gz[..., -1]
        free = np.ones(h.shape, bool); eye = np.eye(m); shape = h.shape[:-2]
        for turn in range(8):
            C, D = np.zeros(shape + (n, m, m)), np.zeros(shape + (n, m))
            for k in range(1, n - 1):
                on = free[..., k, :]; lo, hi = ax[..., k - 1, :], ax[..., k, :]
                M = S[..., k, :, :] - (lo + hi)[..., None] * eye + lo[..., None] * C[..., k - 1, :, :]; r = rhs[..., k, :] - lo * D[..., k - 1, :]
                M = np.where(on[..., None], M, eye); r = np.where(on, r, 0.); up = np.where(on[..., None], hi[..., None] * eye, 0.)
                X = np.linalg.solve(M, np.concatenate([-up, r[..., None]], -1)); C[..., k, :, :], D[..., k, :] = X[..., :m], X[..., m]
            p = np.zeros(shape + (n, m))
            for k in range(n - 2, 0, -1): p[..., k, :] = np.einsum("...ij,...j->...i", C[..., k, :, :], p[..., k + 1, :]) + D[..., k, :]
            bad = p < -10.
            if not (bad & free).any(): break
            free &= ~bad
        return np.maximum(p, 0), kx, mu

    def moment(self, e, tilt):
        h = self.shape(self.film(e, tilt)); touch = h.min((-1, -2)) < 2e-6; p, kx, mu = self.pressure(np.maximum(h, 2e-6), self.T); line = 2 * self.dz * (p * self.w).sum(-1)
        return np.where(touch, -np.inf, (line * np.sin(self.a)).sum(-1)), touch, line, h, p, kx, mu

    def settle(self, e):
        """Tilt of every pad without a moment on its button. A front edge that opens moves the pressure backwards, so there is one answer."""
        lo, hi = np.full(self.pads, -1.) * self.unit, np.full(self.pads, 8.) * self.unit; mid = self.tilt; k = np.linspace(0, 1, 9)[:, None]
        tries = np.sort(np.concatenate([lo + (hi - lo) * k ** 1.5, mid[None] + self.unit * np.array([-.06, -.01, .01, .06])[:, None]]), 0)
        for turn in range(5):
            M, touch, *_ = self.moment(e, tries)
            if touch.all(0).any(): return None
            good = M > 0; first = np.argmax(good, 0); none = ~good.any(0); i = np.arange(self.pads); first = np.where(none, len(tries) - 1, np.maximum(first, 1))
            lo, hi = tries[first - 1, i], tries[first, i]
            if turn < 4: tries = lo + (hi - lo) * np.linspace(0, 1, 9)[:, None]
        a, b = M[first - 1, i], M[first, i]; f = np.where(np.isfinite(a) & (b > a), -a / np.where(b > a, b - a, 1), .999); self.tilt = lo + (hi - lo) * np.clip(f, 0, 1)
        _, touch, line, h, p, kx, mu = self.moment(e, self.tilt[None]); self.out = [x[0] for x in (line, h, p, kx)] + [mu]; ds = self.dx
        return np.array([-(self.out[0] * np.sin(self.q)).sum(), (self.out[0] * np.cos(self.q)).sum()]) * ds       # on the shaft: sideways, up

    def warm(self):
        """Temperature along the films. A tenth of the heat goes into the walls; part of the hot oil of one pad enters the next, the rest comes from the oil in the housing."""
        line, h, p, kx, mu = self.out; g = np.gradient(p, self.dx, axis=1); T, U, w = self.T.copy(), self.U, self.w / self.w.sum(); mean = lambda v: (v * w).sum(-1)
        flow = lambda i, k: max(mean(U * h[i, k] / 2 - h[i, k] ** 3 / (kx[i, k] * mu[i, k]) * g[i, k]), .15 * U * mean(h[i, k])); last, out = T[-1, -1], flow(-1, -1); bath = self.supply + self.bath * self.loss / (self.rho(60) * 1950 * self.flow)
        for lap in range(3):
            loss = 0
            for i in range(self.pads):
                into = flow(i, 0); hot = min(self.carry * out, .95 * into); t = (hot * last + (into - hot) * bath) / into; T[i, 0] = t
                for k in range(1, self.n):
                    hh = h[i, k]; m = self.mu(t); q = flow(i, k); shear = mean(m * U * U / hh * self.soft(hh, t)[2] + hh ** 3 / (kx[i, k] * m) * g[i, k] ** 2)
                    loss += shear * self.dx * self.B; t += .9 * shear * self.dx / (self.rho(t) * 1950 * q); T[i, k] = t
                last, out = t, flow(i, -1)
        self.loss += .5 * (loss - self.loss); self.oil = self.flow; bow = 1.2e-5 * .55 * (T.mean(1) - self.supply) / (2 * self.thick)
        push = np.maximum((line * np.cos(self.a)).sum(1) * self.dx, 0) / (self.B * self.R * self.arc); bow = bow + self.soft_seat * 1.5 * push * (self.B / 2) ** 2 / (2.1e11 * self.thick ** 3); self.bow = self.bow + .5 * (bow - self.bow); return T

    def run(self, rpm, rounds=30, show=False):
        self.rpm, self.U = rpm, 2 * np.pi * self.R * rpm / 60; want = np.array([0, self.load])
        for turn in range(rounds):
            e = self.e.copy(); r = self.settle(e)
            while r is None: e = e * .97; r = self.settle(e)
            r = r - want
            for _ in range(20):
                if np.abs(r).max() < .002 * self.load: break
                d = 4e-4 * self.Cb; J = np.stack([(self.settle(e + d * v) - want - r) / d for v in np.eye(2)], 1); step = -np.linalg.solve(J, r); step *= min(1, .15 * self.Cb / np.abs(step).max())
                for _ in range(8):
                    new = self.settle(e + step)
                    if new is not None and np.abs(new - want).max() < 1.5 * np.abs(r).max(): break
                    step = step / 2
                if new is None: break
                e, r = e + step, new - want
            self.e = e; self.settle(e); T = self.warm(); change = np.abs(T - self.T).max(); self.T = (self.T + T) / 2
            if show: print(turn, np.round(self.e * 1e6, 1), np.round(r), round(self.out[1].min() * 1e6, 1), round(self.T.max(), 1), flush=True)
            if change < .3: break
        return self

    def report(self):
        line, h, p, kx, mu = self.out
        return dict(rpm=self.rpm, load=round(self.load / 1e3), film=round(float(h.min() * 1e6), 1), low=round(float(self.e[1] / self.Cb), 3), peak=round(float(p.max() / 1e6), 2), hot=round(float(self.T.max()), 1),
                    kW=round(self.loss / 1e3), litres=round(self.oil * 6e4), pads=[round(float((line[i] * np.cos(self.a)).sum() * self.dx / 1e3)) for i in range(self.pads)])


if __name__ == "__main__":
    # The table PADS in docs/details.js: one line for each speed.   python pads.py 3000 2000 1000 500
    for rpm in [float(v) for v in sys.argv[1:]] or [3000.]:
        b = Bearing(carry=.9, bath=1.)
        if rpm < 900: b.loss = 5e3; b.T[:] = 60.             # a slow shaft starts from a cooler guess
        r = b.run(rpm).report(); line, h, p, kx, mu = b.out; last = int(np.argmax(p.max((1, 2))))
        r.update(open=round(float(h[last, 0, 0] * 1e6)), low=round(float(b.e[1] * 1e6)), oil=round(float(b.supply + b.loss / (b.rho(60) * 1950 * b.flow)), 1), hill=np.round(line[last, ::3] / line[last].max(), 2).tolist()); print(json.dumps(r), flush=True)
