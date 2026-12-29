"""ST-E2. Conditional internal-consistency check, no traffic measurement."""
import math

def recovery(removed, monthly_growth):
    """Months until normalized load regains the initial level."""
    if not 0 <= removed < 1 or monthly_growth < 0:
        raise ValueError("Use a removal fraction in [0,1) and nonnegative growth")
    if not removed:
        return 0
    if not monthly_growth:
        return math.inf
    return -math.log1p(-removed) / math.log1p(monthly_growth)


if __name__ == '__main__':
    assert recovery(0, .2) == 0
    assert math.isinf(recovery(.3, 0))
    assert recovery(.5, 1) == 1
    print("removed,monthly_growth,months_to_equal_initial_load,load_at_two_months")
    for removed in (.2, .3, .4):
        for rate in (.1, .15, .2, .25):
            t = recovery(removed, rate)
            assert math.isclose((1-removed)*(1+rate)**t, 1)
            print(f'{removed},{rate},{t:.4f},{(1-removed)*(1+rate)**2:.4f}')
