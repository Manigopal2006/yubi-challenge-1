from decimal import Decimal
from math import exp, log


def estimate_demand(price: Decimal, reference_price: Decimal, reference_demand: Decimal,
                    elasticity: Decimal) -> Decimal:
    """Constant-elasticity demand Q=Q0*(P/P0)^(-epsilon)."""
    if reference_price <= 0 or reference_demand < 0 or elasticity < 0:
        raise ValueError("reference_price must be positive; demand and elasticity non-negative")
    if price <= 0:
        return Decimal(0)
    exponent = -elasticity * Decimal(str(log(float(price / reference_price))))
    return reference_demand * Decimal(str(exp(float(exponent))))
