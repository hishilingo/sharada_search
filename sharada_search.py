#!/usr/bin/env python3
"""
Sharada Search - A command-line tool for searching Sanskrit texts
Supports input in Devanagari, IAST, or Roman script
"""

import argparse
import requests
import urllib.parse
from bs4 import BeautifulSoup
import sys
import re
from indic_transliteration import sanscript
from indic_transliteration.sanscript import SchemeMap, SCHEMES

# Simple IAST to Devanagari mapping (basic coverage)
IAST_TO_DEVANAGARI = {
    'a': 'अ', 'ā': 'आ', 'i': 'इ', 'ī': 'ई', 'u': 'उ', 'ū': 'ऊ',
    'ṛ': 'ऋ', 'ṝ': 'ॠ', 'ḷ': 'ऌ', 'ḹ': 'ॡ', 'e': 'ए', 'ai': 'ऐ',
    'o': 'ओ', 'au': 'औ', 'ṃ': 'ं', 'ḥ': 'ः', 'k': 'क', 'kh': 'ख',
    'g': 'ग', 'gh': 'घ', 'ṅ': 'ङ', 'c': 'च', 'ch': 'छ', 'j': 'ज',
    'jh': 'झ', 'ñ': 'ञ', 'ṭ': 'ट', 'ṭh': 'ठ', 'ḍ': 'ड', 'ḍh': 'ढ',
    'ṇ': 'ण', 't': 'त', 'th': 'थ', 'd': 'द', 'dh': 'ध', 'n': 'न',
    'p': 'प', 'ph': 'फ', 'b': 'ब', 'bh': 'भ', 'm': 'म', 'y': 'य',
    'r': 'र', 'l': 'ल', 'v': 'व', 'ś': 'श', 'ṣ': 'ष', 's': 'स',
    'h': 'ह'
}

# Common Roman to Devanagari for basic words
ROMAN_TO_DEVANAGARI = {
    'atman': 'आत्मन्',
    'brahman': 'ब्रह्मन्',
    'karma': 'कर्म',
    'dharma': 'धर्म',
    'moksha': 'मोक्ष',
    'yoga': 'योग',
    'vedanta': 'वेदान्त',
    'advaita': 'अद्वैत',
    'maya': 'माया',
    'samsara': 'संसार',
    'nirvana': 'निर्वाण',
    'guru': 'गुरु',
    'shishya': 'शिष्य',
    'mantra': 'मन्त्र',
    'yantra': 'यन्त्र',
    'tantra': 'तन्त्र',
    'avatar': 'अवतार',
    'avatara': 'अवतार',
    'ishvara': 'ईश्वर',
    'ishwara': 'ईश्वर',
    'purusha': 'पुरुष',
    'prakriti': 'प्रकृति',
    'jiva': 'जीव',
    'jivatman': 'जीवात्मन्',
    'paramatman': 'परमात्मन्',
    'bhakti': 'भक्ति',
    'jnana': 'ज्ञान',
    'vijnana': 'विज्ञान',
    'samadhi': 'समाधि',
    'pranayama': 'प्राणायाम',
    'asana': 'आसन',
    'ahimsa': 'अहिंसा',
    'satya': 'सत्य',
    'tapas': 'तपस्',
    'satsang': 'सत्संग',
    'satsanga': 'सत्संग',
    'sannyasa': 'संन्यास',
    'sannyasi': 'संन्यासी',
    'ashrama': 'आश्रम',
    'varna': 'वर्ण',
    'kama': 'काम',
    'artha': 'अर्थ',
    'moksha': 'मोक्ष',
    'purana': 'पुराण',
    'veda': 'वेद',
    'upanishad': 'उपनिषद्',
    'bhagavad': 'भगवद्',
    'gita': 'गीता',
    'ramayana': 'रामायण',
    'mahabharata': 'महाभारत',
    'shiva': 'शिव',
    'vishnu': 'विष्णु',
    'brahma': 'ब्रह्मा',
    'krishna': 'कृष्ण',
    'rama': 'राम',
    'hanuman': 'हनुमान्',
    'ganesha': 'गणेश',
    'lakshmi': 'लक्ष्मी',
    'saraswati': 'सरस्वती',
    'durga': 'दुर्गा',
    'kali': 'काली',
    'parvati': 'पार्वती',
    'sita': 'सीता',
    'radha': 'राधा',
    'om': 'ओम्',
    'aum': 'ओम्',
    'namaste': 'नमस्ते',
    'pranama': 'प्रणाम',
    'shanti': 'शान्ति',
    'peace': 'शान्ति',
    'ahankara': 'अहंकार',
    'buddhi': 'बुद्धि',
    'manas': 'मनस्',
    'chitta': 'चित्त',
    'vritti': 'वृत्ति',
    'samskara': 'संस्कार',
    'vasana': 'वासना',
    'adhyaropa': 'अध्यारोप',
    'apavada': 'अपवाद',
    'viveka': 'विवेक',
    'vairagya': 'वैराग्य'
}

def is_devanagari(text):
    """Check if text contains Devanagari characters"""
    return bool(re.search(r'[\u0900-\u097F]', text))

def simple_iast_to_devanagari(text):
    """Convert IAST to Devanagari (basic implementation)"""
    result = text
    # Sort by length (longest first) to handle multi-character mappings
    for iast, deva in sorted(IAST_TO_DEVANAGARI.items(), key=lambda x: len(x[0]), reverse=True):
        result = result.replace(iast, deva)
    return result

def roman_to_devanagari(text):
    """Convert common Roman words to Devanagari"""
    text_lower = text.lower()
    if text_lower in ROMAN_TO_DEVANAGARI:
        return ROMAN_TO_DEVANAGARI[text_lower]
    
    # If not in dictionary, try basic IAST conversion
    return simple_iast_to_devanagari(text)

def iast_to_devanagari(text):
    """Convert IAST to Devanagari using indic-transliteration library"""
    try:
        return sanscript.transliterate(text, sanscript.IAST, sanscript.DEVANAGARI)
    except Exception as e:
        print(f"Warning: Could not transliterate IAST input: {e}")
        # Fallback to simple conversion
        return simple_iast_to_devanagari(text)

def roman_to_devanagari_smart(text):
    """Smart Roman to Devanagari conversion"""
    text_lower = text.lower()
    
    # First check dictionary for exact matches
    if text_lower in ROMAN_TO_DEVANAGARI:
        return ROMAN_TO_DEVANAGARI[text_lower]
    
    # For other Roman words, try using the transliteration library with ISO scheme
    # which is better for simple Roman transliteration
    try:
        # Try ITRANS scheme first (more common for Roman input)
        result = sanscript.transliterate(text, sanscript.ITRANS, sanscript.DEVANAGARI)
        # If the result is very different from input, fall back to simple conversion
        if result and result != text:
            return result
    except:
        pass
    
    # Fallback to simple character-by-character conversion
    return simple_iast_to_devanagari(text)

def convert_to_devanagari(text):
    """Convert input text to Devanagari"""
    if is_devanagari(text):
        return text
    
    # Check if text contains IAST diacritics first
    iast_chars = set('āīūṛṝḷḹēōṃḥṅñṭḍṇśṣ')
    if any(char in iast_chars for char in text):
        # Use proper IAST to Devanagari conversion
        return iast_to_devanagari(text)
    
    # For Roman text (no IAST diacritics), use smart conversion
    return roman_to_devanagari_smart(text)

def devanagari_to_iast(text):
    """Convert Devanagari text to IAST"""
    try:
        return sanscript.transliterate(text, sanscript.DEVANAGARI, sanscript.IAST)
    except Exception as e:
        print(f"Warning: Could not transliterate to IAST: {e}")
        return text

def devanagari_to_roman(text):
    """Convert Devanagari text to Roman (simplified)"""
    try:
        # First convert to IAST, then simplify
        iast_text = sanscript.transliterate(text, sanscript.DEVANAGARI, sanscript.IAST)
        # Simple IAST to Roman conversion (removing diacritics)
        roman_text = iast_text
        # Remove common diacritics
        replacements = {
            'ā': 'a', 'ī': 'i', 'ū': 'u', 'ṛ': 'ri', 'ṝ': 'ri', 'ḷ': 'li', 'ḹ': 'li',
            'ṃ': 'm', 'ḥ': 'h', 'ṅ': 'n', 'ñ': 'n', 'ṭ': 't', 'ṭh': 'th', 'ḍ': 'd', 'ḍh': 'dh',
            'ṇ': 'n', 'ś': 'sh', 'ṣ': 'sh'
        }
        for iast_char, roman_char in replacements.items():
            roman_text = roman_text.replace(iast_char, roman_char)
        return roman_text
    except Exception as e:
        print(f"Warning: Could not transliterate to Roman: {e}")
        return text

def transliterate_text(text, output_format):
    """Transliterate text to specified format"""
    if output_format == 'iast':
        return devanagari_to_iast(text)
    elif output_format == 'roman':
        return devanagari_to_roman(text)
    else:
        return text  # Keep original Devanagari

def build_search_url(search_term):
    """Build the search URL with all texts selected"""
    # URL encode the search term
    encoded_term = urllib.parse.quote(search_term)
    
    # Use the fixed URL structure from your example, just replacing the search term
    base_url = "https://advaitasharada.sringeri.net/search/advanced"
    fixed_params = "toggleAllgrp1=&check_bhashya%5B%5D=Isha&check_bhashya%5B%5D=Kena_pada&check_bhashya%5B%5D=Kena_vakya&check_bhashya%5B%5D=Kathaka&check_bhashya%5B%5D=Prashna&check_bhashya%5B%5D=Mundaka&check_bhashya%5B%5D=Mandukya&check_bhashya%5B%5D=Taitiriya&check_bhashya%5B%5D=Aitareya&check_bhashya%5B%5D=Chandogya&check_bhashya%5B%5D=Brha&check_bhashya%5B%5D=Gita&check_bhashya%5B%5D=BS&toggleAllgrp2=&check_prakarana%5B%5D=vivekachudamani&check_prakarana%5B%5D=shatashloki&check_prakarana%5B%5D=sarvavedantasiddhantasarasangraha&check_prakarana%5B%5D=hastamalakiya-bhashya&check_prakarana%5B%5D=shrutisarasamuddharanam&check_prakarana%5B%5D=hastamalakiyam&check_prakarana%5B%5D=vedantaparibhasha&check_prakarana%5B%5D=vedantasara&check_prakarana%5B%5D=nyayarakshamani&check_prakarana%5B%5D=vivaranaprameyasangraha&toggleAllgrp3=&check_prakarana%5B%5D=advaitasiddhi&check_prakarana%5B%5D=shastra-siddanthalesha-sangraha&check_vyakhya%5B%5D=krishnalankara&toggleAllgrp4=&check_vyakhya%5B%5D=panchapadika&check_vyakhya%5B%5D=vaktavyakashika&check_vyakhya%5B%5D=vaiyasika-nyayamala&check_vyakhya%5B%5D=pratnaprabha&check_vyakhya%5B%5D=purnanandi&check_vyakhya%5B%5D=bhamati&check_vyakhya%5B%5D=nyayanirnaya&check_vyakhya%5B%5D=taittiriya-vartika&check_vyakhya%5B%5D=taittiriya-vanamala&check_vyakhya%5B%5D=anandagiri-Taittiriya&check_vyakhya%5B%5D=anandagiri-Isha&check_vyakhya%5B%5D=anandagiri-Kena_pada&check_vyakhya%5B%5D=anandagiri-Kena_vakya&check_vyakhya%5B%5D=anandagiri-Kathaka&check_vyakhya%5B%5D=anandagiri-Prashna&check_vyakhya%5B%5D=anandagiri-Mundaka&check_vyakhya%5B%5D=anandagiri-Mandukya&check_vyakhya%5B%5D=anandagiri-Aitareya&check_vyakhya%5B%5D=anandagiri-Chandogya&check_vyakhya%5B%5D=anandagiri-Brha&check_vyakhya%5B%5D=anandagiri-gita&check_vyakhya%5B%5D=brihadaranyakabhashya-vartika&check_vyakhya%5B%5D=kalpataru&check_vyakhya%5B%5D=parimala&submit=%E0%A4%85%E0%A4%A8%E0%A5%8D%E0%A4%B5%E0%A5%87%E0%A4%B7%E0%A4%A3%E0%A4%AE%E0%A5%8D"
    
    return f"{base_url}?stringData={encoded_term}&{fixed_params}"

def search_sharada(search_term):
    """Perform search on Advaita Sharada website"""
    try:
        # Convert to Devanagari if needed
        devanagari_term = convert_to_devanagari(search_term)
        print(f"Searching for: {devanagari_term}")
        
        # Build URL
        url = build_search_url(devanagari_term)
        
        # Make request
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        
        # Parse HTML
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Extract search results
        results = []
        
        # Look for search results (this may need adjustment based on actual HTML structure)
        result_divs = soup.find_all('div', class_='search-result') or soup.find_all('div', class_='result')
        
        if not result_divs:
            # Try to find any div containing search results
            result_divs = soup.find_all('div', string=lambda text: text and devanagari_term in text)
        
        if result_divs:
            for div in result_divs:
                text = div.get_text(strip=True)
                if text and len(text) > 10:  # Filter out very short results
                    results.append(text)
        else:
            # If no specific results found, try to extract main content
            main_content = soup.find('div', class_='content') or soup.find('main') or soup.find('body')
            if main_content:
                text = main_content.get_text(strip=True)
                if devanagari_term in text:
                    # Extract paragraphs containing the search term
                    paragraphs = text.split('\n')
                    for para in paragraphs:
                        if devanagari_term in para and len(para.strip()) > 20:
                            results.append(para.strip())
        
        if not results:
            return f"No results found for '{devanagari_term}'. The search was performed but no matching content was found."
        
        return results
        
    except requests.RequestException as e:
        return f"Error performing search: {e}"
    except Exception as e:
        return f"Unexpected error: {e}"

def main():
    parser = argparse.ArgumentParser(
        description='Search Sanskrit texts on Advaita Sharada website',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  python sharada_search.py "atman" -c
  python sharada_search.py "atman" -t
  python sharada_search.py "आत्मन्" -t results.txt
  python sharada_search.py "ātman" --transliterate roman
  python sharada_search.py "atman" -c --transliterate iast
        '''
    )
    
    parser.add_argument('search_term', help='Word to search for (Devanagari, IAST, or Roman)')
    
    output_group = parser.add_mutually_exclusive_group(required=False)
    output_group.add_argument('-c', '--console', action='store_true', 
                             help='Output results to console')
    output_group.add_argument('-t', '--text', metavar='FILENAME', 
                             default='output.txt', nargs='?',
                             help='Output results to text file (default: output.txt)')
    
    parser.add_argument('--transliterate', '--trans', choices=['roman', 'iast', 'devanagari'], 
                       default='devanagari', help='Output transliteration format (default: devanagari)')
    
    args = parser.parse_args()
    
    # Perform search
    print(f"Searching for '{args.search_term}'...")
    results = search_sharada(args.search_term)
    
    # Prepare output
    if isinstance(results, list):
        output_text = f"Search Results for '{args.search_term}':\n\n"
        for i, result in enumerate(results, 1):
            # Apply transliteration if requested
            if args.transliterate != 'devanagari':
                transliterated_result = transliterate_text(result, args.transliterate)
                output_text += f"{i}. {transliterated_result}\n\n"
            else:
                output_text += f"{i}. {result}\n\n"
        output_text += f"Total results found: {len(results)}"
        
        # Add transliteration note if applied
        if args.transliterate != 'devanagari':
            output_text += f"\n\nNote: Results transliterated to {args.transliterate.upper()}"
    else:
        output_text = results
        # Apply transliteration to error messages if they contain Devanagari
        if args.transliterate != 'devanagari' and is_devanagari(output_text):
            output_text = transliterate_text(output_text, args.transliterate)
    
    # Output results
    if args.console:
        print("\n" + "="*50)
        print(output_text)
        print("="*50)
    else:
        # Default to file output if neither -c nor -t is specified, or if -t is used
        filename = args.text if args.text else 'output.txt'
        try:
            # Always overwrite the file (clear existing content)
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(output_text)
            print(f"Results saved to {filename}")
        except Exception as e:
            print(f"Error writing to file: {e}")
            sys.exit(1)

if __name__ == "__main__":
    main()
