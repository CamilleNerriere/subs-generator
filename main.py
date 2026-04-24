import os

MAX_FILE_SIZE = 300 * 1024 * 1024  # 300 Mo
SUPPORTED_AUDIO_FORMATS = {'.mp3', '.wav',}

def main(audio_file_path):
    file_name, file_extension = os.path.splitext(audio_file_path)
    if file_extension not in SUPPORTED_AUDIO_FORMATS:
        print(f'Unsupported audio file extension: {file_extension}')