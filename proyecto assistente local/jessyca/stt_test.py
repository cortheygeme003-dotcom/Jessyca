import stt

def test_stt_cache():
    stt._ambient_noise_adjusted = False
    stt._recognizer = None
