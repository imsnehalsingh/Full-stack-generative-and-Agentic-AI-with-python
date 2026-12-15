import tiktoken

enc = tiktoken.encoding_for_model("gpt-4o")

text = "Hey There! My name is Snehal Singh"
tokens = enc.encode(text)

# Tokens [25216, 3274, 0, 3673, 1308, 382, 72892, 5512, 44807]
print("Tokens", tokens)

decoded = enc.decode([25216, 3274, 0, 3673, 1308, 382, 72892, 5512, 44807])
print("Decoded", decoded)