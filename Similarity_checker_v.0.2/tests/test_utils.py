from bs4 import BeautifulSoup  # Used to parse and clean HTML content
from difflib import SequenceMatcher  # Used to calculate string similarity
from numpy import dot  # Dot product for vector calculations
from numpy.linalg import norm  # Norm (magnitude) for vector normalization

def clean_html(html: str) -> str:
    """
    Cleans HTML content by removing tags and extracting visible text.
    
    Args:
        html (str): The raw HTML string.
    
    Returns:
        str: Cleaned and normalized text extracted from the HTML.
    """
    # Parse the HTML content using BeautifulSoup
    soup = BeautifulSoup(html, "html.parser")
    
    # Remove specific unwanted tags (e.g., style, script, metadata)
    for tag in soup(["style", "script", "head", "meta", "link"]):
        tag.decompose()
    
    # Extract the visible text and normalize spaces
    text = soup.get_text(separator=" ").strip()
    return " ".join(text.split())  # Remove extra spaces

def cosine_similarity(vec1, vec2) -> float:
    """
    Calculates cosine similarity between two vectors.
    
    Args:
        vec1 (numpy.ndarray): First vector.
        vec2 (numpy.ndarray): Second vector.
    
    Returns:
        float: Cosine similarity score (value between -1 and 1).
    """
    # Dot product divided by the product of vector magnitudes
    return dot(vec1, vec2) / (norm(vec1) * norm(vec2))

def string_similarity(str1: str, str2: str) -> float:
    """
    Calculates string similarity between two strings using SequenceMatcher.
    
    Args:
        str1 (str): First string.
        str2 (str): Second string.
    
    Returns:
        float: Similarity score (value between 0 and 1).
    """
    # Ratio of matching sequences between the two strings
    return SequenceMatcher(None, str1, str2).ratio()
