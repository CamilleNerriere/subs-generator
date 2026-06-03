import datetime
import traceback

from pydub import AudioSegment

from .audio_analyser_vosk import convert_and_transcript_vosk
from .audio_analyser_whisper import convert_and_transcript_whisper
import srt

def convert_to_timedelta(timestamp):
    seconds = int(timestamp)
    microseconds = int((timestamp - seconds) * 1_000_000)
    delta = datetime.timedelta(seconds=seconds, microseconds=microseconds)
    return delta

def generate_srt(audio_path, group_word_length, model):
    audio = AudioSegment.from_file(audio_path)

    try:

        if model == "vosk":
            if group_word_length is None:
                sub_data = convert_and_transcript_vosk(audio)
            else:
                sub_data = convert_and_transcript_vosk(audio, group_word_length)

        elif model == "whisper":
            if group_word_length is None:
                sub_data = convert_and_transcript_whisper(audio)
            else:
                sub_data = convert_and_transcript_whisper(audio, group_word_length)

        else:
            print(f"Unknown model: {model}")
            exit(1)

        subs = []

        for data in sub_data:
            sub = srt.Subtitle(
                index = data["index"] + 1,
                start = convert_to_timedelta(data["start"]),
                end = convert_to_timedelta(data["end"]),
                content = data["content"],
            )
            subs.append(sub)

        print("Subtitles generated")

        return srt.compose(subs)
    except Exception as e:
        print(f"Type: {type(e).__name__}")
        print(f"Message: {e}")
        traceback.print_exc()


