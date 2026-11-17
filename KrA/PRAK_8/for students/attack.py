import subprocess

ORACLE_BIN = "./oracle" # Path to the oracle executable
N = 8
Q = 17

def sub_poly(p1, p2):
    """Sub the two polynomials p1 and p2."""
    return [(p1[i] - p2[i]) % Q for i in range(N)]

def query_oracle(u, v):
    """Send a ciphertext (u, v) to the oracle and return the obtained plaintext.
       u and v are lists of integers.
       Returns a list of integers (0 and 1) corresponding to the bits of the decrypted ciphertext.
    """
    args = [str(x) for x in u + v]

    # Run the oracle executable
    result = subprocess.run(
        [ORACLE_BIN] + args, capture_output=True, text=True, check=True
    )

    # Convert the output string in a list
    bits = [int(b) for b in result.stdout.strip().split()]
    return bits


def run_attack():
    """Get the private key, s, sending 2 requests to the oracle.
       Returns a list of integers (-1, 0 or 1) corresponding the private key, s.
    """
    # TODO: Get the private key, s, calling twice to query_oracle().
    u = [0] * N
    u[0] = 1

    rounded_down = Q // 4
    rounded_up   = rounded_down + 1
    high         = rounded_down + 2

    print(rounded_down)
    print(rounded_up)
    print(high)

    v = [rounded_up] * N
    x_1 = query_oracle(u, v) # Non dauden 1-ak s gakoan
    print(x_1)

    for i in range(N):
        if x_1[i] == 0:
            x_1[i] = 1
        else:
            x_1[i] = 0
    print(x_1)

    v = [rounded_down] * N
    x_minus_1 = query_oracle(u, v) # Non dauden 1-ak s gakoan
    print(x_minus_1)

    for i in range(N):
        if x_minus_1[i] == 1:
            x_minus_1[i] = -1
        else:
            x_minus_1[i] = 0
    print(x_minus_1)

    x = [0] * N
    for i in range(N):
        x[i] = x_1[i] | x_minus_1[i]
    print(x)

if __name__ == "__main__":
    secret = run_attack()
    print(f"Clave secreta recuperada por el ataque: {secret}")
