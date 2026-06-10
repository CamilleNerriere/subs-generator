import time

import numpy as np
import whisper
from pydub import AudioSegment

import torch

from audio_handler.create_audio_samples import split_audio_samples

TARGET_SAMPLE_RATE = 16000
TARGET_CHANNELS = 1
SEPARATORS = [",", ".", "!", "?", ":", ";"]

torch.set_num_threads(2)  #

# Memo result structure =
# {'result':
#      [
#          {'probability': 1.0, 'end': 1.44, 'start': 0.54, 'word': 'balthazar'},
#          {'probability': 1.0, 'end': 1.8, 'start': 1.47, 'word': "s'en"}
#        ],
# 'text' : 'complete text',
# }

def clean_text(group_of_words: list):
    final_words = []
    reversed_words = group_of_words[::-1]
    i = 0

    while i < len(reversed_words):
        word = reversed_words[i]

        if (word["word"].startswith("'") or word["word"].startswith("-")) and i < len(reversed_words) - 1:

            prev_word = reversed_words[i + 1]
            recomposed_word = [prev_word, word]
            skip = 2

            while recomposed_word[0]["word"].startswith("'") or recomposed_word[0]["word"].startswith("-"):
                prev_word = reversed_words[i + skip]
                recomposed_word.insert(0, prev_word)
                skip += 1

            rewritten_word = {
                "word" : "".join(w["word"] for w in recomposed_word),
                "start" : recomposed_word[0]["start"],
                "end" : recomposed_word[-1]["end"],
                "probability" : sum(w["probability"] for w in recomposed_word)/len(recomposed_word),
            }

            final_words.insert(0, rewritten_word)
            i = i + skip

        else:
            final_words.insert(0, word)
            i += 1

    return final_words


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


def count_chars(words):
    chars = 0
    for word in words:
        chars += len(word["word"].strip())
    return chars


def generate_audio_text(audio_texts, group, start):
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


def get_audio_texts(result, group_word_length, max_characters, start):
    all_words = []
    for segment in result["segments"]:
        words = segment["words"]
        all_words.extend(words)

    audio_texts = []

    all_words = clean_text(all_words)

    if group_word_length:
        for i in range(0, len(all_words), group_word_length):
            group_start = i
            group_end = i + group_word_length if i + group_word_length < len(all_words) else len(all_words)
            group = all_words[group_start:group_end]
            if not group:
                continue
            generate_audio_text(audio_texts, group, start)

    if max_characters:
        i = 0
        group = []
        while i < len(all_words):
            nb_of_chars = count_chars(group)
            last_char = all_words[i]["word"][-1]

            if nb_of_chars > max_characters:
                generate_audio_text(audio_texts, group, start)
                group = []
                # i stay the same
                continue

            if last_char in SEPARATORS:
                group.append(all_words[i])
                generate_audio_text(audio_texts, group, start)
                group = []
                i+=1
                continue

            # default
            group.append(all_words[i])
            i+=1

    return audio_texts


def transcript_audio(model, wav_data, group_word_length, max_characters, start):
    result = model.transcribe(wav_data, language="fr", word_timestamps=True)
    audio_texts = get_audio_texts(result, group_word_length, max_characters, start)

    return audio_texts


def convert_and_transcript_whisper(audio, group_word_length, max_characters):
    model = whisper.load_model("small")
    chunks = split_audio_samples(audio)
    audio_texts = []
    start = 0

    for i, chunk in enumerate(chunks):
        sample = audiosegment_to_ndarray(chunk)
        audio_chunk_text = transcript_audio(model, sample, group_word_length, max_characters, start)
        audio_texts.extend(audio_chunk_text)
        duration = len(chunk) / 1000
        start += duration

        time.sleep(20)

    if not audio_texts:
        raise ValueError("Failed to generate transcription")

    return audio_texts
