import pyaudio

try:
    # Test setting to verbose (1)
    pyaudio.set_verbose(1)
    if pyaudio.get_verbose() != 1:
        print("Failed to set verbose to 1")
    else:
        print("Successfully set verbose to 1")

    # Test setting to not verbose (0)
    pyaudio.set_verbose(0)
    if pyaudio.get_verbose() != 0:
        print("Failed to set verbose to 0")
    else:
        print("Successfully set verbose to 0")

except Exception as e:
    print(f"Exception: {e}")
