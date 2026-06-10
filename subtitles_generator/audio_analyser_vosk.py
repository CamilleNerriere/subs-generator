import io
import json
import os
import wave
from functools import lru_cache

from vosk import Model, KaldiRecognizer

from audio_handler.create_audio_samples import split_audio_samples
from utils import AudioProcessingError

TARGET_SAMPLE_RATE = 16000
TARGET_CHANNELS = 1

@lru_cache(maxsize=1)
def get_vosk_model(model_name="vosk-model-fr-0.22"):
    base_dir = os.path.dirname(os.path.abspath(__file__))
    model_path = os.path.join(base_dir, model_name)
    if not os.path.exists(model_path):
        raise AudioProcessingError(
            "Vosk model not found. Download it and put it in 'subtitles_generator'")
    return Model(model_path)

def get_remaining_final_words(recognizer, group_word_length, start, audio_texts):
    final_words = json.loads(recognizer.FinalResult())

    if "result" in final_words:
        words = final_words["result"]
        for i in range(0, len(words), group_word_length):
            group = words[i:i + group_word_length]
            group_text = " ".join([word["word"] for word in group])
            start_time = group[0]["start"] + start
            end_time = group[-1]["end"] + start
            audio_texts.append({"index": i, "start": start_time, "end": end_time, "content": group_text, })

    return audio_texts


def get_audio_texts(wf, recognizer, chunk_size, group_word_length, start):
    audio_texts = []

    print("Start getting audio texts")
    while True:
        data = wf.readframes(chunk_size)
        if len(data) == 0:
            break
        if recognizer.AcceptWaveform(data):
            text_extract = json.loads(recognizer.Result())
            if "result" in text_extract:
                words = text_extract["result"]
                for i in range(0, len(words), group_word_length):
                    group = words[i:i + group_word_length]
                    group_text = " ".join([word["word"] for word in group])
                    start_time = group[0]["start"] + start
                    end_time = group[-1]["end"] + start
                    audio_texts.append({"index" : i, "start": start_time, "end": end_time, "content": group_text,})

    get_remaining_final_words(recognizer, group_word_length, start, audio_texts)

    return audio_texts

def transcript_audio(wav_data, model, group_word_length, start, chunk_size=8000):
    with wave.open(wav_data, "rb") as wf:  # open wav file in binary mode

        if wf.getnchannels() != 1 or wf.getframerate() != 16000:
            raise AudioProcessingError("Invalid wav format: must be mono 16kHz")

        rec = KaldiRecognizer(model, wf.getframerate())
        rec.SetWords(True)  # timestamp for every words

        audio_texts = get_audio_texts(wf, rec, chunk_size, group_word_length, start)

    return audio_texts

def convert_and_transcript_vosk(audio, group_word_length, max_characters):
    model = get_vosk_model()
    chunks = split_audio_samples(audio)
    audio_texts = []
    start = 0

    for i, chunk in enumerate(chunks):
        with io.BytesIO() as buffer:
            chunk.set_channels(1).set_frame_rate(16000).set_sample_width(2).export(buffer, format="wav")
            buffer.seek(0)
            wav_data = buffer
            audio_chunk_text = transcript_audio(wav_data, model, group_word_length, start)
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