from pathlib import Path


message_file = Path("/app/message.txt")
print(message_file.read_text().strip())
