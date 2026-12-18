message = "abc"
data = message.encode("utf-8")

original_length = len(data) * 8
data = bytearray(data)
data.append(128)
while len(data) % 64 != 56:
    data.append(0)
data.extend(original_length.to_bytes(8, "big"))

print("Original length:", original_length, "bits")
print("Padded length:", len(data), "bytes")
print("Bytes:", data.hex())