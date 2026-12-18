from sha256 import sha256


def merkle_root(records):
    if not records:
        raise ValueError("Records must not be empty")

    hashes = [sha256(record) for record in records]

    while len(hashes) > 1:
        if len(hashes) % 2 != 0:
            hashes.append(hashes[-1])

        next_level = []

        for i in range(0, len(hashes), 2):
            combined = hashes[i] + hashes[i + 1]
            next_level.append(sha256(combined))

        hashes = next_level

    return hashes[0]


def merkle_proof(records, index):
    if not records:
        raise ValueError("Records must not be empty")

    if type(index) is not int or not 0 <= index < len(records):
        raise ValueError("Record index is out of range")

    hashes = [sha256(record) for record in records]
    proof = []

    while len(hashes) > 1:
        if len(hashes) % 2 != 0:
            hashes.append(hashes[-1])

        if index % 2 == 0:
            proof.append({
                "side": "right",
                "hash": hashes[index + 1]
            })
        else:
            proof.append({
                "side": "left",
                "hash": hashes[index - 1]
            })

        next_level = []

        for i in range(0, len(hashes), 2):
            combined = hashes[i] + hashes[i + 1]
            next_level.append(sha256(combined))

        hashes = next_level
        index //= 2

    return proof


def verify_proof(record, proof, expected_root):
    if not isinstance(proof, list):
        return False

    current_hash = sha256(record)

    for step in proof:
        if not isinstance(step, dict):
            return False

        side = step.get("side")
        sibling_hash = step.get("hash")

        if not isinstance(sibling_hash, str):
            return False

        if (
            len(sibling_hash) != 64
            or any(char not in "0123456789abcdef" for char in sibling_hash)
        ):
            return False

        if side == "left":
            current_hash = sha256(sibling_hash + current_hash)
        elif side == "right":
            current_hash = sha256(current_hash + sibling_hash)
        else:
            return False

    return current_hash == expected_root


if __name__ == "__main__":
    records = ["a", "b", "c"]
    root = merkle_root(records)

    for index, record in enumerate(records):
        proof = merkle_proof(records, index)
        print(f"Record {index}:", verify_proof(record, proof, root))

    proof = merkle_proof(records, 0)
    print("Changed record:", verify_proof("changed", proof, root))

    single_proof = merkle_proof(["a"], 0)
    print("Single proof:", single_proof)
    print(
        "Single record:",
        verify_proof("a", single_proof, merkle_root(["a"]))
    )