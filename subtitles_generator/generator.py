import datetime
import os
import tempfile
from .audio_analyser import convert_and_transcript
import srt
from utils import logger

def create_temp_file(file, file_format):
    temp_path = None

    try:
        # IMPORTANT : Remettre le curseur au début AVANT de lire
        if hasattr(file, 'seek'):
            file.seek(0)

        with tempfile.NamedTemporaryFile(delete=False, suffix=f'.{file_format}') as temp_file:
            temp_path = temp_file.name

            if hasattr(file, 'read'):
                content = file.read()
                if not content:
                    raise ValueError("Empty content or cursor not at the beginning")
                temp_file.write(content)

                # Remettre le curseur du fichier original au début pour d'autres utilisations
                if hasattr(file, 'seek'):
                    file.seek(0)
            else:
                temp_file.write(file)

            temp_file.flush()
            os.fsync(temp_file.fileno())

        logger.info(f"Temp file created : {temp_path}")
        return temp_path
    except Exception as e:
        logger.error(f"Error while creating temp file: {e}")

def convert_to_timedelta(timestamp):
    seconds = int(timestamp)
    microseconds = int((timestamp - seconds) * 1_000_000)
    delta = datetime.timedelta(seconds=seconds, microseconds=microseconds)
    return delta

def generate_srt(input_file, group_word_length):
    audio = create_temp_file(input_file, ".mp3")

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
        logger.error(f"Error while generating srt: {e}")
    finally: os.remove(audio)


