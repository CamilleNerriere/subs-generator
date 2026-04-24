import datetime

from pydub import AudioSegment

from .audio_analyser import convert_and_transcript
import srt

def convert_to_timedelta(timestamp):
    seconds = int(timestamp)
    microseconds = int((timestamp - seconds) * 1_000_000)
    delta = datetime.timedelta(seconds=seconds, microseconds=microseconds)
    return delta

def generate_srt(audio_path, group_word_length):
    audio = AudioSegment.from_file(audio_path)

    try:
        if group_word_length is None:
            sub_data = convert_and_transcript(audio)
        else:
            sub_data = convert_and_transcript(audio, group_word_length)

        subs = []

        for data in sub_data:
            sub = srt.Subtitle(
                index = data["index"] + 1,
                start = convert_to_timedelta(data["start"]),
                end = convert_to_timedelta(data["end"]),
                content = data["content"],
            )
            subs.append(sub)

        return srt.compose(subs)
    except Exception as e:
        print(f"Error while generating srt: {e}")


