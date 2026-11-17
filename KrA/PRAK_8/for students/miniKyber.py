#!/usr/bin/env python3

import random
import time

# Parameters
Q = 34
N = 4

# All polynomial in this code are in a ring module Q and grade N-1 and are stored as a list of N coefficients.
def sub_poly(p1, p2):
    """Sub the two polynomials p1 and p2."""
    return [(p1[i] - p2[i]) % Q for i in range(N)]

def add_poly(p1, p2):
    """Add the two polynomials p1 and p2."""
    return [(p1[i] + p2[i]) % Q for i in range(N)]

def mul_poly(p1, p2):
    """Multiply the two polynomials p1 and p2."""
    # Multiplication (convolution)
    res = [0] * (2 * N)
    for i in range(N):
        for j in range(N):
            res[i+j] += p1[i] * p2[j]
    # Reduction module X^N + 1
    reduced = [0] * N
    for i in range(N):
        reduced[i] = (res[i] - res[i+N]) % Q
    return reduced

def rand_poly(start=0, stop=Q-1):
    """Return a polynomial with random coefficients between start and stop (both included)."""
    return [random.randint(start, stop) for i in range(N)]

def keygen():
    """Generate a public-private key pair. The public key will be a tuple of two polynomials, a and b.
       The private key will be a polynomial, s, with coeffiecients -1, 0 or 1.
       It must return a tuple of two values: the public key (a tuple itself) and the private key.
    """
    # TODO: Implement b = a*s + e and return ((a, b), s)
    s = rand_poly(-1, 1)
    e = rand_poly(-1, 1) # Q oso txikia delako, errorea handiegia denez, ez du ondo deszifratuko. Baina handiagoarekin bai
    a = rand_poly()

    b = add_poly(mul_poly(s, a), e)
    
    return ((a, b), s)

def encrypt(pk, plaintext):
    """Encrypt plaintext using the publick key pk.
       The public key is a tuple of two polynomials, a and b.
       The plaintext must be a polynomial with all coefficients being 0 or 1.
       It returns a tuple of two polynomials, u and v.
    """
    e1 = rand_poly(-1, 1)
    e2 = rand_poly(-1, 1)
    r = rand_poly(0, 1)
    a, b = pk
    u = add_poly(mul_poly(a, r), e1)
    m = [c * Q//2 for c in plaintext]
    v = add_poly(add_poly(mul_poly(b, r), e2), m)
    return u, v

def decrypt(sk, cipher):
    """Decrypt the cipher using the secret (private) key.
       The secret key is a polynomial with all coefficients being -1, 0 or 1.
       the cipher is a tuple of two polynomials, u and v.
       It returns a polynomial where the coefficients correspond to the bits of the plaintext.
    """
    # TODO: Compute m = v - u*s and get the plaintext's bits from it
    u, v = cipher
    m = sub_poly(v, mul_poly(u, sk))

    bits = [0] * N
    for i in range(len(m)):
        bit = m[i] % Q
        if bit >= Q // 4 and bit < 3 * Q // 4:
            bits[i] = 1

    return bits

def main():
    num_runs = 200
    bads = 0
    start_time = time.time()
    for i in range(num_runs):
        plaintext = rand_poly(0, 1)
        pk, sk = keygen()
        cipher = encrypt(pk, plaintext)
        decrypted = decrypt(sk, cipher)

        if decrypted != plaintext:
            bads += 1
    end_time = time.time()

    print(f'{1000*(end_time-start_time)/num_runs:.2f} ms per encryption/decryption process with Q={Q} and N={N}.')
    print(f'Incorrect runs: {bads} of {num_runs} ({100.0*bads/num_runs}%)')

if __name__ == '__main__':
    main()

