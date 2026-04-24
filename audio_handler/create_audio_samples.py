from pydub import AudioSegment
from pydub.silence import detect_silence


def get_silent_threshold(audio):
    dbfs = audio.dBFS
    return dbfs - 10


def split_audio_samples(audio, interval_ms=120_000, min_silence_len=300, search_window_ms=10_000):
    silence_threshold = get_silent_threshold(audio)
    chunks = []
    start = 0

    while start < len(audio):
        target = start + interval_ms

        # if we're further than audio end
        if target > len(audio):
            chunks.append(audio[start:])
            break

        window_start = max(start, target - search_window_ms)
        window = audio[window_start:target]

        silences = detect_silence(window, min_silence_len=min_silence_len, silence_thresh=silence_threshold)

        if silences:
            last_silence_start, last_silence_end = silences[-1]
            cut_point = window_start + (last_silence_start + last_silence_end) // 2
        else:
            cut_point = target

        chunks.append(audio[start:cut_point])
        start = cut_point

    return chunks



