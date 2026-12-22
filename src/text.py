
import re
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
from nltk.stem import PorterStemmer

# Initialize stemmer
stemmer = PorterStemmer()

# Stop words
stop_words = set(ENGLISH_STOP_WORDS)


def clean_text(s):

    # Handle missing values
    if s is None:
        return []

    s = str(s)

    # 1. Convert to lowercase
    s = s.lower()

    # 2. Remove web addresses
    s = re.sub(r'https?://\S+|www\.\S+', '', s)

    # 3. Remove order references
    s = re.sub(r'\border\s*#?\s*ord\d+\b', '', s)

    # 4. Remove user mentions
    s = re.sub(r'@\w+', '', s)

    # 5. Remove hashtags
    s = re.sub(r'#\w+', '', s)

    # 6. Remove punctuation and digits
    s = re.sub(r'[^a-z\s]', ' ', s)

    # 7. Tokenize into words
    tokens = s.split()

    return tokens


def preprocess(s):

    # Apply basic cleaning
    tokens = clean_text(s)

    # Remove stop words
    tokens = [
        word for word in tokens
        if word not in stop_words
    ]

    # Apply stemming
    tokens = [
        stemmer.stem(word)
        for word in tokens
    ]

    return tokens
