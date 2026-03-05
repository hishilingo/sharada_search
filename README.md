# Sharada Search Tool

A command-line tool for searching Sanskrit texts on the Advaita Sharada website (https://advaitasharada.sringeri.net/). The tool supports input in Devanagari, IAST (International Alphabet of Sanskrit Transliteration), or common Roman script.

## Features

- Search Sanskrit texts across multiple categories (Bhashya, Prakarana, Vyakhya)
- Input support for Devanagari, IAST, and common Roman transliterations
- Automatic conversion from Roman/IAST to Devanagari for search
- Output to console or text file
- Cross-platform compatibility

## Installation

1. Make sure you have Python 3.6 or higher installed
2. Install the required dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### Basic syntax:
```bash
python sharada_search.py "search_term" [-c | -t filename] [--transliterate {devanagari,iast,roman}]
```

### Options:
- `-c`, `--console`: Display results in the console
- `-t`, `--text`: Save results to a text file
- `--transliterate`: Choose output script format (default: devanagari)
  - `devanagari`: Output in Devanagari script
  - `iast`: Output in IAST (International Alphabet of Sanskrit Transliteration)
  - `roman`: Output in Roman script

### Examples:

1. Search for "atman" and display results in console (default Devanagari output):
```bash
python sharada_search.py "atman" -c
```

2. Search for "आत्मन्" (Devanagari) and save to file:
```bash
python sharada_search.py "आत्मन्" -t results.txt
```

3. Search for "ātman" (IAST) and display in console:
```bash
python sharada_search.py "ātman" -c
```

4. Search for "brahman" and save to file:
```bash
python sharada_search.py "brahman" -t brahman_results.txt
```

5. Search for "purusha" with IAST transliteration output:
```bash
python sharada_search.py "purusha" -c --transliterate iast
```

6. Search for "adhyāropa" (IAST input) with Roman transliteration output:
```bash
python sharada_search.py "adhyāropa" -c --transliterate roman
```

7. Search for "avatar" and save IAST results to file:
```bash
python sharada_search.py "avatar" -t avatar_results.txt --transliterate iast
```

## Supported Input Formats

### 1. Devanagari
Direct input in Devanagari script:
- आत्मन्
- ब्रह्मन्
- कर्म

### 2. IAST (International Alphabet of Sanskrit Transliteration)
Uses diacritical marks:
- ātman
- brahman
- karma

### 3. Common Roman Words
Common Sanskrit words in Roman script:
- atman → आत्मन्
- brahman → ब्रह्मन्
- karma → कर्म
- dharma → धर्म
- moksha → मोक्ष
- yoga → योग
- vedanta → वेदान्त
- advaita → अद्वैत
- maya → माया
- samsara → संसार

## Search Scope

The tool searches across all available texts on the Advaita Sharada website, including:

### Bhashya (Commentaries)
- Isha, Kena, Kathaka, Prashna, Mundaka, Mandukya
- Taitiriya, Aitareya, Chandogya, Brihadaranyaka
- Bhagavad Gita, Brahma Sutras

### Prakarana (Treatises)
- Vivekachudamani, Shatashloki, Vedantasara
- Advaitasiddhi, Nyayarakshamani, and others

### Vyakhya (Sub-commentaries)
- Panchapadika, Bhamati, Kalpataru
- Anandagiri's commentaries, Vartika texts, and others

## Requirements

- Python 3.6+
- requests library
- beautifulsoup4 library
- indic-transliteration library

## Notes

- The script supports accurate transliteration between Devanagari, IAST, and Roman scripts
- Uses the `indic-transliteration` library for high-quality script conversion
- Common Sanskrit words are pre-mapped for better Roman-to-Devanagari accuracy
- Results are extracted from the website's HTML structure
- Internet connection is required for searches
- Output defaults to saving in `output.txt` if no specific output option is provided

## Troubleshooting

1. **Module not found errors**: Make sure to install dependencies with `pip install -r requirements.txt`
2. **No results found**: The search term might not exist in the texts, or the website structure might have changed
3. **Encoding issues**: Use UTF-8 compatible terminal/console for proper Devanagari display

## License

This tool is for educational and research purposes. Please respect the terms of use of the Advaita Sharada website.
Idea / Development: Hishiryo, 2026.


