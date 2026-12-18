import json
import time
from pathlib import Path

from sha256 import sha256
from merkle import merkle_root


CHAIN_FILE = Path(__file__).resolve().parent / "chain.json"


def hash_header(header):
    serialized = json.dumps(
        header,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False
    )
    return sha256(serialized)


def save_state(state):
    with CHAIN_FILE.open("w", encoding="utf-8") as file:
        json.dump(state, file, ensure_ascii=False, indent=2)


def load_state():
    if CHAIN_FILE.exists():
        with CHAIN_FILE.open("r", encoding="utf-8") as file:
            return json.load(file)

    records = ["Genesis block"]

    header = {
        "index": 0,
        "timestamp": int(time.time()),
        "previous_hash": "0" * 64,
        "merkle_root": merkle_root(records),
        "miner": "genesis",
        "nonce": 0
    }

    genesis = {
        "header": header,
        "records": records,
        "hash": hash_header(header)
    }

    state = {
        "chain": [genesis],
        "pending": []
    }

    save_state(state)
    return state


def mine_block(state, miner):
    records = [f"reward -> {miner}: 50"] + list(state["pending"])

    header = {
        "index": len(state["chain"]),
        "timestamp": int(time.time()),
        "previous_hash": state["chain"][-1]["hash"],
        "merkle_root": merkle_root(records),
        "miner": miner,
        "nonce": 0
    }

    block_hash = hash_header(header)

    while not block_hash.startswith("00"):
        header["nonce"] += 1
        block_hash = hash_header(header)

    block = {
        "header": header,
        "records": records,
        "hash": block_hash
    }

    state["chain"].append(block)
    state["pending"].clear()
    save_state(state)

    return block

def verify_chain(state):
    if not isinstance(state, dict):
        return False, "Invalid state format"

    chain = state.get("chain")

    if not isinstance(chain, list):
        return False, "Invalid chain format"

    if not chain:
        return False, "Blockchain is empty"

    for position, block in enumerate(chain):
        prefix = f"Block {position}:"

        try:
            if not isinstance(block, dict):
                return False, f"{prefix} invalid block format"

            header = block["header"]
            records = block["records"]
            saved_hash = block["hash"]

            if not isinstance(header, dict):
                return False, f"{prefix} invalid header format"

            required = (
                "index", "timestamp", "previous_hash",
                "merkle_root", "miner", "nonce"
            )

            for field in required:
                if field not in header:
                    return False, f"{prefix} missing field {field}"

            for field in ("index", "timestamp", "nonce"):
                if type(header[field]) is not int or header[field] < 0:
                    return False, f"{prefix} invalid {field}"

            for field in ("previous_hash", "merkle_root", "miner"):
                if not isinstance(header[field], str):
                    return False, f"{prefix} invalid {field}"

            if not isinstance(saved_hash, str):
                return False, f"{prefix} invalid hash format"

            if (
                not isinstance(records, list)
                or not records
                or not all(isinstance(record, str) for record in records)
            ):
                return False, f"{prefix} invalid records format"

            if header["index"] != position:
                return False, f"{prefix} wrong index"

            expected_previous = (
                "0" * 64 if position == 0
                else chain[position - 1]["hash"]
            )

            if header["previous_hash"] != expected_previous:
                return False, f"{prefix} wrong previous hash"

            if merkle_root(records) != header["merkle_root"]:
                return False, f"{prefix} wrong Merkle root"

            if hash_header(header) != saved_hash:
                return False, f"{prefix} wrong block hash"

            if position > 0 and not saved_hash.startswith("00"):
                return False, f"{prefix} invalid proof of work"

        except KeyError as error:
            return False, f"{prefix} missing field {error.args[0]}"
        except (TypeError, ValueError, OverflowError):
            return False, f"{prefix} invalid block data"

    return True, "Blockchain is valid"

if __name__ == "__main__":
    state = load_state()
    block = mine_block(state, "Nuradil")

    print("Block mined:")
    print(json.dumps(block, ensure_ascii=False, indent=2))
    print("Total blocks:", len(state["chain"]))