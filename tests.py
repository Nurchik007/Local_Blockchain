import tempfile
from pathlib import Path

import blockchain
from sha256 import sha256
from merkle import merkle_root, merkle_proof, verify_proof


def run_tests():
    assert sha256("") == (
        "e3b0c44298fc1c149afbf4c8996fb92427"
        "ae41e4649b934ca495991b7852b855"
    ), "Empty string SHA-256 failed"

    assert sha256("abc") == (
        "ba7816bf8f01cfea414140de5dae2223"
        "b00361a396177a9cb410ff61f20015ad"
    ), "abc SHA-256 failed"

    records = ["a", "b", "c"]
    root = merkle_root(records)

    assert root == (
        "0bdf27bf7ec894ca7cadfe491ec1a3ece"
        "840f117989e8c5e9bd7086467bf6c38"
    ), "Merkle root failed"

    for index, record in enumerate(records):
        proof = merkle_proof(records, index)

        assert verify_proof(record, proof, root) is True, (
            f"Valid proof failed for record {index}"
        )

        assert verify_proof("changed", proof, root) is False, (
            f"Changed record accepted for record {index}"
        )

    original_chain_file = blockchain.CHAIN_FILE

    try:
        with tempfile.TemporaryDirectory() as directory:
            blockchain.CHAIN_FILE = Path(directory) / "chain.json"

            state = blockchain.load_state()
            state["pending"].append("Alice -> Bob: 10")
            blockchain.save_state(state)

            block = blockchain.mine_block(state, "TestMiner")

            assert block["hash"].startswith("00"), "Mining failed"

            valid, message = blockchain.verify_chain(state)
            assert valid is True, message

            loaded_state = blockchain.load_state()
            assert loaded_state == state, "Saved state differs"

            loaded_state["chain"][-1]["records"][1] = "Alice -> Bob: 999"

            valid, message = blockchain.verify_chain(loaded_state)
            assert valid is False, "Changed record was not detected"

    finally:
        blockchain.CHAIN_FILE = original_chain_file

    hash_abc = sha256("abc")
    hash_abd = sha256("abd")

    difference = int(hash_abc, 16) ^ int(hash_abd, 16)
    changed_bits = bin(difference).count("1")

    print("SHA-256 abc:", hash_abc)
    print("SHA-256 abd:", hash_abd)
    print(f"Avalanche effect: {changed_bits} / 256 bits changed")
    print("All tests passed")


if __name__ == "__main__":
    run_tests()