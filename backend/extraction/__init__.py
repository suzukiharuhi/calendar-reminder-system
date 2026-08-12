from .base import Extractor
from .keyword_extractor import KeywordExtractor

default_extractor: Extractor = KeywordExtractor()