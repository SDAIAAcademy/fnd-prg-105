"""The budget guard: a run starts only if the tenancy stays within a share of its cap."""


def allowed(estimate_sar: float, spent_sar: float, cap_sar: float, share: float = 0.8) -> bool:
    """True when what is already spent plus this run's estimate stays at or under share x cap.
    Money already spent counts, deleted resources included."""
    return spent_sar + estimate_sar <= share * cap_sar
