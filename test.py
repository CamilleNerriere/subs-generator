words = [" Coucou", " C", "'est", " vraiment", " c", "'est", "-à", "-dire"]

def clean_text(group_of_words: list):
    final_words = []
    reversed_words = group_of_words[::-1]

    i = 0
    while i < len(reversed_words):
        word = reversed_words[i]

        if (word.startswith("'") or word.startswith("-")) and i < len(reversed_words) - 1:

            prev_word = reversed_words[i + 1]
            recomposed_word = prev_word + word
            skip = 2

            while recomposed_word.startswith("'") or recomposed_word.startswith("-"):
                prev_word = reversed_words[i + skip]
                recomposed_word = prev_word + recomposed_word
                skip += 1

            final_words.insert(0, recomposed_word)

            i = i + skip

        else:
            final_words.insert(0, word)
            i += 1

    return final_words

text = clean_text(words)

print(text)

