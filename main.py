import os

from subtitles_generator import generate_srt
from subtitles_generator.audio_analyser import convert_and_transcript

MAX_FILE_SIZE = 300 * 1024 * 1024  # 300 Mo
SUPPORTED_AUDIO_FORMATS = {'.mp3', '.wav',}

def main(audio_file_path, group_word_length):
    file_name, file_extension = os.path.splitext(audio_file_path)
    if file_extension not in SUPPORTED_AUDIO_FORMATS:
        print(f'Unsupported audio file extension: {file_extension}')

    with open("output.srt", "w", encoding="utf-8") as f:
        f.write(generate_srt(audio_file_path, group_word_length))


audio_path = "test.wav"

main(audio_path, 5)