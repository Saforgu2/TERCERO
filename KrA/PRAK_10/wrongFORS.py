
import hashlib
import secrets

N = 32       # Hash size in bytes
K = 10       # Number of trees
A = 4        # Tree height
LEAVES = 1 << A

def H(data):
    """Compute the SHA-2 hash. Returns a Bytes object."""
    return hashlib.sha256(data).digest()


def hash_leaf(secret):
    """Compute a leave from a secret. Returns a Bytes object."""
    # Tag to distinguish leafs and internal nodes
    return H(b"\x00" + secret)


def hash_node(left, right):
    """Compute a node from its children. Returns a Bytes object."""
    return H(b"\x01" + left + right)


def derive_secret(seed, tree_index, leaf_index):
    """
    Derives the secret of a leaf.
    The computed value is deterministic given a seed, a tree index and a leaf index.
    This way the tree can be rebuilt from the seed as many times as needed.
    This reduces memory requirements, but augments the computational cost.
    Returns a Bytes object.
    """
    return H(
        b"\x02"
        + seed
        + tree_index.to_bytes(4, "big")
        + leaf_index.to_bytes(4, "big")
    )


def message_indices(digest):
    """
    Gets K indices of A bits each from the digest.
    Returns a list of K integers.
    """

    # Represent the digest as a string of '0' and '1' characters.
    digest = int.from_bytes(digest, "big")
    bits = format(digest, 'b').zfill(256)
    
    return [int(bits[i * A:(i + 1) * A], 2) for i in range(K)]

    # The previous code is easy to understand, but inefficient.
    # This is the efficient way to do it:
    # mask = (1 << A) - 1 # An integer with A bits set to 1, i.e. 2**A - 1

    # return [(digest >> (256 - (i + 1) * A)) & mask for i in range(K)]


def build_tree(leaves):
    """
    Builds a complete Merkle tree.
    Returns its levels, from the leaves to the root, as a list of A+1 lists of Bytes objects.
    The first list contains the 2**A leaves, the next their 2**(A-1) parents... The last list contains just the root.
    """
    levels = [leaves]

    while len(levels[-1]) > 1:
        current = levels[-1]
        parent = [hash_node(current[i], current[i + 1]) for i in range(0, len(current), 2)]
        levels.append(parent)

    return levels


def get_authentication_path(levels, leaf_index):
    """
    Get the siblings needed to autenticate a leaf.
    Returns a list of Bytes objects.
    """
    path = []
    index = leaf_index

    for level in levels[:-1]:
        path.append(level[index ^ 1]) # index XOR 1: it flips the lowest bit
        index //= 2 # integer division

    return path


def keygen():
    """
    Generate the secret key (seed) and public key (a root per tree).
    It returns a tuple of two Bytes objects: the private and the public keys.
    """
    sk = secrets.token_bytes(N)
    roots = b''

    for t in range(K):
        leaves = [
            hash_leaf(derive_secret(sk, t, j))
            for j in range(LEAVES)
        ]
        levels = build_tree(leaves)
        roots += levels[-1][0]

    return sk, H(roots)


def sign(sk, digest):
    """
    Sign the message revealing one secret and an authentication path per tree.
    Returns a list of 2-tuples. Each tuple contains a Bytes object (the secret corresponding to a leave) and
    a list of A Bytes objects (the nodes of the authentication path for that leave).
    """
    indices = message_indices(digest)
    signature = []

    for t, index in enumerate(indices):
        leaves = [
            hash_leaf(derive_secret(sk, t, j))
            for j in range(LEAVES)
        ]
        levels = build_tree(leaves)

        secret = derive_secret(sk, t, index)
        path = get_authentication_path(levels, index)

        signature.append((secret, path))

    return signature


def verify(pk, digest, signature):
    """Verify the signature building all the roots. Returns a boolean."""
    if len(signature) != K:
        return False

    indices = message_indices(digest)

    roots = b''
    for t, index in enumerate(indices):
        secret, path = signature[t]

        if len(path) != A:
            return False

        node = hash_leaf(secret)
        for sibling in path:
            if index % 2 == 0:
                node = hash_node(node, sibling)
            else:
                node = hash_node(sibling, node)
            index = index // 2

        roots += node
        
    return H(roots) == pk


def test(sk, pk):
    digest = H(b'Mensaje a cifrar.')
    signature = sign(sk, digest)

    if verify(pk, digest, signature):
        print('First digest signed and signature verified as correct. :)')
    else:
        print('Something was wrong with the first signature! :(')

    zeroes = b'\x00' * N
    zeroes_signature = sign(sk, zeroes)
    if verify(pk, zeroes, zeroes_signature):
        print('Zeroes digest signed and signature verified as correct! :)')
    else:
        print('Something went wrong with the zeroes\' signature. :(')

    random_digest = secrets.token_bytes(N)
    if verify(pk, random_digest, zeroes_signature):
        print('Random digest verified as correct with the zeroes\' signature! :(')
    else:
        print('Random digest verified as incorrect with the zeroes\' signature. :)')


if __name__ == '__main__':
    sk = bytes.fromhex('15a56f8a249c18be7da759c77a259ddda2ba13fca834e4bdb8ae993df41e8892')
    pk = bytes.fromhex('300fc2ee631f3dc2672033861c8fcef788c96a92e8e9b7018ff527a16dbf24dc')
    
    test(sk, pk)


