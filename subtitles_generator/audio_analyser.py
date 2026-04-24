import shutil
import subprocess
import wave
import json

from vosk import Model, KaldiRecognizer
import os
import tempfile
from functools import lru_cache

from utils import safe_remove

from utils import logger
from utils import AudioProcessingError

TARGET_SAMPLE_RATE = 16000
TARGET_CHANNELS = 1



def convert_audio_to_wave(input_file):
    logger.debug(f"Start converting {input_file} to WAV")

    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp_wav:
        output_file = tmp_wav.name

    if not shutil.which('ffmpeg'):
        raise AudioProcessingError("ffmpeg is not installed or not accessible in PATH")

    # -y : replace file if exists
    # only show errors in logs
    result = subprocess.run([
        'ffmpeg',
        '-y',
        '-loglevel', 'error',
        '-i', input_file,
        '-ar', str(TARGET_SAMPLE_RATE),  # 16kHz
        '-ac', str(TARGET_CHANNELS),  # mono -> better for vosk
        output_file
    ], capture_output=True, text=True)

    if result.returncode != 0:
        logger.error(f"Error converting mp4 to wav : {result.stderr}")
        raise AudioProcessingError("Invalid audio format or Invalid audio file.")
    else:
        logger.info(f"Wave converted : {output_file}")

    return output_file


@lru_cache(maxsize=1)
def get_vosk_model(model_name="vosk-model-fr-0.22"):
    base_dir = os.path.dirname(os.path.abspath(__file__))
    model_path = os.path.join(base_dir, model_name)
    if not os.path.exists(model_path):
        raise AudioProcessingError(
            "Vosk model not found. Download it and put it in 'audio_analyser/")
    return Model(model_path)


def get_remaining_final_words(recognizer, group_word_length, audio_texts):
    final_words = json.loads(recognizer.FinalResult())
    logger.debug(f"Final words: {final_words}")

    if "result" in final_words:
        words = final_words["result"]
        for i in range(0, len(words), group_word_length):
            group = words[i:i + group_word_length]
            group_text = " ".join([word["word"] for word in group])
            start_time = group[0]["start"]
            end_time = group[-1]["end"]
            audio_texts.append({"index": i, "start": start_time, "end": end_time, "content": group_text, })

    return audio_texts


def get_audio_texts(wf, recognizer, chunk_size, group_word_length):
    audio_texts = []

    logger.debug("Start getting audio texts")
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
                    start_time = group[0]["start"]
                    end_time = group[-1]["end"]
                    audio_texts.append({"index" : i, "start": start_time, "end": end_time, "content": group_text,})

    get_remaining_final_words(recognizer, group_word_length, audio_texts)

    return audio_texts


def transcript_audio(input_file, group_word_length, chunk_size=8000):
    model = get_vosk_model()

    with wave.open(input_file, "rb") as wf:  # open wav file in binary mode -> need to be a wav file

        if wf.getnchannels() != 1 or wf.getframerate() != 16000:
            raise AudioProcessingError("Invalid wav format: must be mono 16kHz")

        rec = KaldiRecognizer(model, wf.getframerate())
        rec.SetWords(True)  # timestamp for every words

        audio_texts = get_audio_texts(wf, rec, chunk_size, group_word_length)

    return audio_texts


def convert_and_transcript(temp_file_path, group_word_length=10):
    converted_file = None
    try:
        converted_file = convert_audio_to_wave(temp_file_path)

        if not os.path.exists(converted_file):
            raise ValueError("Failed to convert audio file")

        transcription = transcript_audio(converted_file, group_word_length)

        if not transcription:
            raise ValueError("Failed to generate transcription")

        return transcription

    finally:
        if converted_file:
            safe_remove(converted_file)


# Memo result structure =
# {'result':
#      [
#          {'conf': 1.0, 'end': 1.44, 'start': 0.54, 'word': 'balthazar'},
#          {'conf': 1.0, 'end': 1.8, 'start': 1.47, 'word': "s'en"}
#        ],
# 'text' : 'complete text',
# }