"""Публичные контракты модулей.

Модули импортируют контракты конкретных модулей через подмодули:
`nu.psi.contracts.alpha`, `nu.psi.contracts.beta` и т.д.

Агрегат `Contracts` — удобная точка доступа для инструментов и тестов,
но сами модули его не используют (иначе возникнет циклический импорт).
"""

from . import alpha, beta, delta, epsilon, gamma, iota, mu, sigma, zeta


class Contracts:
    """Namespace со ссылками на контракты всех модулей."""

    alpha = alpha.AlphaContract
    beta = beta.BetaContract
    gamma = gamma.GammaContract
    delta = delta.DeltaContract
    epsilon = epsilon.EpsilonContract
    zeta = zeta.ZetaContract
    iota = iota.IotaContract
    sigma = sigma.SigmaContract
    mu = mu.MuContract


__all__ = [
    "Contracts",
    "alpha",
    "beta",
    "gamma",
    "delta",
    "epsilon",
    "zeta",
    "iota",
    "sigma",
    "mu",
]
