"""Genie (Gottlieb System 1): bookkeeping field 10, six least-significant-first digits."""
def high_game(data):
    if len(data) < 256:
        raise ValueError('Incomplete Genie save')
    digits = data[0xa0:0xa6]
    if any(d > 9 for d in digits):
        raise ValueError('Invalid Genie score digits')
    return sum(d * 10**i for i,d in enumerate(digits))
