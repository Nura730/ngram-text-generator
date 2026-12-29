"""Simple measures of generated text."""
from .ngram import tokenize


def distinct_n(lines, n=2):
    grams = []

    for line in lines:
        tokens = tokenize(line)

        for i in range(len(tokens) - n + 1):
            gram = tuple(tokens[i:i+n])
            grams.append(gram)

    if not grams:
        return 0.0

    return len(set(grams)) / len(grams)


def copy_rate(generated, training_lines):
    training_set = set(training_lines)

    if not generated:
        return 0.0

    copied = 0

    for line in generated:
        if line in training_set:
            copied += 1

    return copied / len(generated)