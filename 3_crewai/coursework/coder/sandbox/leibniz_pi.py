from decimal import Decimal, getcontext


def calculate_pi_terms(n_terms: int) -> Decimal:
    # Set enough precision for 1,000,000 terms
    getcontext().prec = 30

    total = Decimal(0)
    sign = 1

    for i in range(n_terms):
        denominator = 2 * i + 1
        term = Decimal(1) / Decimal(denominator)
        if sign == 1:
            total += term
        else:
            total -= term
        sign *= -1

    return total * 4


if __name__ == "__main__":
    result = calculate_pi_terms(1_000_000)
    print(result)
