import numpy as np
import whisper
from pydub import AudioSegment

from audio_handler.create_audio_samples import split_audio_samples

TARGET_SAMPLE_RATE = 16000
TARGET_CHANNELS = 1


def audiosegment_to_ndarray(segment: AudioSegment, target_sr: int = 16000) -> np.ndarray:
    samples = np.array(segment.get_array_of_samples())
    samples = samples.reshape(segment.channels, -1, order='F')

    # Prendre le canal mono (moyen si stéréo)
    if samples.shape[0] > 1:
        samples = np.mean(samples, axis=0)
    else:
        samples = samples[0]

    # Normaliser en float32 [-1, 1]
    samples = samples.astype(np.float32) / 32768.0  # Pour 16-bit

    # Resample si besoin (utilisez librosa.resample si sr différent)
    if segment.frame_rate != target_sr:
        from librosa import resample
        samples = resample(samples, orig_sr=segment.frame_rate, target_sr=target_sr)

    return samples


def get_audio_texts(result, group_word_length, start):
    all_words = []
    for segment in result["segments"]:
        words = segment["words"]
        all_words.extend(words)

    audio_texts = []

    for i in range(0, len(all_words), group_word_length):
        group_start = i
        group_end = i + group_word_length if i + group_word_length < len(all_words) else len(all_words)
        group = all_words[group_start:group_end]
        if not group:
            continue

        index = len(audio_texts) + 1
        start_time = group[0]["start"] + start
        end_time = group[-1]["end"] + start
        content = " ".join(w["word"].strip() for w in group)

        audio_texts.append({
            "index": index,
            "start": start_time,
            "end": end_time,
            "content": content,
        })


    return audio_texts


def transcript_audio(model, wav_data, group_word_length, start):
    result = model.transcribe(wav_data, language="fr", word_timestamps=True)
    audio_texts = get_audio_texts(result, group_word_length, start)

    return audio_texts


def convert_and_transcript_whisper(audio, group_word_length=10):
    model = whisper.load_model("turbo")
    chunks = split_audio_samples(audio)
    audio_texts = []
    start = 0

    for i, chunk in enumerate(chunks):
        sample = audiosegment_to_ndarray(chunk)
        audio_chunk_text = transcript_audio(model, sample, group_word_length, start)
        audio_texts.extend(audio_chunk_text)
        duration = len(chunk) / 1000
        start += duration

    if not audio_texts:
        raise ValueError("Failed to generate transcription")

    return audio_texts

# Memo result structure =
# {'result':
#      [
#          {'conf': 1.0, 'end': 1.44, 'start': 0.54, 'word': 'balthazar'},
#          {'conf': 1.0, 'end': 1.8, 'start': 1.47, 'word': "s'en"}
#        ],
# 'text' : 'complete text',
# }