import os


message = os.getenv("APP_MESSAGE", "Hello from the image default!")
print(message)
