import argparse
import os

from subtitles_generator import generate_srt

MAX_FILE_SIZE = 1000 * 1024 * 1024  # 1000 Mo
SUPPORTED_AUDIO_FORMATS = {'.mp3', '.wav',}


def main():
    parser : argparse.ArgumentParser = argparse.ArgumentParser()
    parser.add_argument('--audio_path', metavar='audio_path', type=str, help='Path to the audio file', required=True)
    parser.add_argument('--output_path', metavar='output_path', type=str, help='Path to the output srt file', required=True)
    parser.add_argument('--group_word_length', metavar='group_word_length', type=int, default=None, help='Group word length')
    parser.add_argument('--max_characters', metavar='max_characters', type=int, default=None, help='Max number of characters per subtitle')
    parser.add_argument('--model', metavar='transcription model', type=str, help='Choose a model : whisper or vosk')
    args = parser.parse_args()

    if args.group_word_length is None and args.max_characters is None:
        args.group_word_length = 5

    file_name, file_extension = os.path.splitext(args.audio_path)
    if file_extension not in SUPPORTED_AUDIO_FORMATS:
        print(f'Unsupported audio file extension: {file_extension}')
        return

    if args.model == "vosk" and args.max_characters:
        print("Max characters per subtitle is only supported for whisper model")
        return

    output_path = args.output_path if args.output_path else file_name + '.srt'

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(generate_srt(args.audio_path, args.group_word_length, args.max_characters, args.model))

if __name__ == "__main__":
    main()


