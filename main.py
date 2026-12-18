import json

from blockchain import (
    load_state,
    save_state,
    mine_block,
    verify_chain
)
from merkle import merkle_proof, verify_proof


def main():
    miner = input("Miner name: ").strip()

    while not miner:
        miner = input("Enter a non-empty miner name: ").strip()

    while True:
        print("\nAuthor: Uzakbayev Nuradil | Interface: automatic")
        print(f"Miner: {miner}")
        print("1. Add record")
        print("2. Show pending records")
        print("3. Mine block")
        print("4. Verify blockchain")
        print("5. Show blockchain")
        print("6. Merkle proof")
        print("0. Exit")

        command = input("Choose: ").strip()

        if command == "0":
            print("Goodbye!")
            break

        try:
            state = load_state()
        except (OSError, ValueError) as error:
            print(f"Cannot load chain.json: {error}")
            continue

        if command == "1":
            record = input("Record: ").strip()

            if not record:
                print("Record must not be empty")
                continue

            try:
                state = load_state()
            except (OSError, ValueError) as error:
                print(f"Cannot load chain.json: {error}")
                continue

            state["pending"].append(record)
            save_state(state)
            print("Record added")

        elif command == "2":
            if not state["pending"]:
                print("No pending records")
            else:
                for number, record in enumerate(state["pending"], start=1):
                    print(f"{number}. {record}")

        elif command == "3":
            valid, message = verify_chain(state)

            if not valid:
                print(f"Mining cancelled: {message}")
                continue

            block = mine_block(state, miner)
            header = block["header"]

            print("\nBlock mined")
            print("Index:", header["index"])
            print("Records:", len(block["records"]))
            print("Merkle root:", header["merkle_root"])
            print("Nonce:", header["nonce"])
            print("Hash:", block["hash"])

        elif command == "4":
            valid, message = verify_chain(state)
            print(message)

        elif command == "5":
            for block in state["chain"]:
                print(json.dumps(block, ensure_ascii=False, indent=2))

        elif command == "6":
            try:
                block_index = int(input("Block index (from 0): "))
                record_index = int(input("Record index (from 0): "))
            except ValueError:
                print("Indexes must be integers")
                continue

            try:
                state = load_state()
            except (OSError, ValueError) as error:
                print(f"Cannot load chain.json: {error}")
                continue

            valid, message = verify_chain(state)

            if not valid:
                print(f"Cannot build proof: {message}")
                continue

            if not 0 <= block_index < len(state["chain"]):
                print("Block index is out of range")
                continue

            block = state["chain"][block_index]
            records = block["records"]

            if not 0 <= record_index < len(records):
                print("Record index is out of range")
                continue

            record = records[record_index]
            proof = merkle_proof(records, record_index)
            expected_root = block["header"]["merkle_root"]
            result = verify_proof(record, proof, expected_root)

            print("Record:", record)
            print("Proof:")
            print(json.dumps(proof, ensure_ascii=False, indent=2))
            print("Expected root:", expected_root)
            print("Proof valid:", result)

        else:
            print("Unknown command")


if __name__ == "__main__":
    main()