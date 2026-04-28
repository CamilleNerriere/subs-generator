import argparse
import os

from subtitles_generator import generate_srt

MAX_FILE_SIZE = 300 * 1024 * 1024  # 300 Mo
SUPPORTED_AUDIO_FORMATS = {'.mp3', '.wav',}

def main():
    parser : argparse.ArgumentParser = argparse.ArgumentParser()
    parser.add_argument('--audio_path', metavar='audio_path', type=str, help='Path to the audio file')
    parser.add_argument('--output_path', metavar='output_path', type=str, help='Path to the output srt file')
    parser.add_argument('--group_word_length', metavar='group_word_length', type=int, help='Group word length')
    parser.add_argument('--model', metavar='transcription model', type=str, help='Choose a model : whisper or vosk')
    args = parser.parse_args()

    file_name, file_extension = os.path.splitext(args.audio_path)
    if file_extension not in SUPPORTED_AUDIO_FORMATS:
        print(f'Unsupported audio file extension: {file_extension}')
        return

    with open(args.output_path, "w", encoding="utf-8") as f:
        f.write(generate_srt(args.audio_path, args.group_word_length, args.model))

if __name__ == "__main__":
    main()


