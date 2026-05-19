"""
Search engine for MemCore memory engine.

Implements hybrid search combining:
- TF-IDF (Term Frequency-Inverse Document Frequency)
- BM25 (Best Matching 25)
- Tag-based filtering
"""

from collections import Counter
from math import log
from typing import Dict, List, Optional, Set, Tuple
import re
import string

from memcore.models import Memory, SearchResult


class TextProcessor:
    """Text preprocessing utilities."""
    
    # Common English stop words
    STOP_WORDS = {
        'a', 'an', 'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
        'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'been',
        'be', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would',
        'could', 'should', 'may', 'might', 'must', 'shall', 'can', 'need',
        'it', 'its', 'this', 'that', 'these', 'those', 'i', 'you', 'he',
        'she', 'we', 'they', 'what', 'which', 'who', 'when', 'where', 'why',
        'how', 'all', 'each', 'every', 'both', 'few', 'more', 'most', 'other',
        'some', 'such', 'no', 'nor', 'not', 'only', 'own', 'same', 'so',
        'than', 'too', 'very', 'just', 'also', 'now', 'here', 'there', 'then',
    }
    
    @classmethod
    def tokenize(cls, text: str) -> List[str]:
        """
        Tokenize text into words.
        
        Args:
            text: Input text
            
        Returns:
            List of lowercase tokens
        """
        # Convert to lowercase
        text = text.lower()
        
        # Remove punctuation
        text = text.translate(str.maketrans('', '', string.punctuation))
        
        # Split into words
        tokens = text.split()
        
        # Remove stop words and short tokens
        tokens = [t for t in tokens if t not in cls.STOP_WORDS and len(t) > 1]
        
        return tokens
    
    @classmethod
    def extract_keywords(cls, text: str, top_n: int = 10) -> List[Tuple[str, int]]:
        """
        Extract top keywords from text.
        
        Args:
            text: Input text
            top_n: Number of top keywords to return
            
        Returns:
            List of (keyword, frequency) tuples
        """
        tokens = cls.tokenize(text)
        counter = Counter(tokens)
        return counter.most_common(top_n)


class TFIDFSearch:
    """
    TF-IDF based search engine.
    
    TF-IDF = Term Frequency * Inverse Document Frequency
    - TF: How often a term appears in a document
    - IDF: How rare a term is across all documents
    """
    
    def __init__(self):
        """Initialize TF-IDF search engine."""
        self.documents: Dict[str, List[str]] = {}  # doc_id -> tokens
        self.document_freq: Dict[str, int] = Counter()  # term -> doc count
        self.term_freq: Dict[str, Counter] = {}  # doc_id -> term -> count
        self._idf_cache: Dict[str, float] = {}
    
    def index(self, doc_id: str, content: str) -> None:
        """
        Index a document.
        
        Args:
            doc_id: Document ID
            content: Document content
        """
        tokens = TextProcessor.tokenize(content)
        self.documents[doc_id] = tokens
        self.term_freq[doc_id] = Counter(tokens)
        
        # Update document frequency
        unique_terms = set(tokens)
        for term in unique_terms:
            self.document_freq[term] += 1
        
        # Clear IDF cache
        self._idf_cache.clear()
    
    def remove(self, doc_id: str) -> None:
        """
        Remove a document from the index.
        
        Args:
            doc_id: Document ID to remove
        """
        if doc_id not in self.documents:
            return
        
        tokens = self.documents[doc_id]
        unique_terms = set(tokens)
        
        for term in unique_terms:
            self.document_freq[term] -= 1
            if self.document_freq[term] <= 0:
                del self.document_freq[term]
        
        del self.documents[doc_id]
        del self.term_freq[doc_id]
        self._idf_cache.clear()
    
    def _idf(self, term: str) -> float:
        """
        Calculate Inverse Document Frequency for a term.
        
        Args:
            term: The term
            
        Returns:
            IDF score
        """
        if term in self._idf_cache:
            return self._idf_cache[term]
        
        n_docs = len(self.documents)
        if n_docs == 0:
            return 0.0
        
        df = self.document_freq.get(term, 0)
        if df == 0:
            return 0.0
        
        # Standard IDF formula with smoothing
        idf = log((n_docs + 1) / (df + 1)) + 1
        self._idf_cache[term] = idf
        return idf
    
    def _tfidf(self, doc_id: str, term: str) -> float:
        """
        Calculate TF-IDF score for a term in a document.
        
        Args:
            doc_id: Document ID
            term: The term
            
        Returns:
            TF-IDF score
        """
        tf = self.term_freq.get(doc_id, Counter()).get(term, 0)
        if tf == 0:
            return 0.0
        
        # Log-normalized TF
        tf_score = 1 + log(tf)
        idf_score = self._idf(term)
        
        return tf_score * idf_score
    
    def search(self, query: str, limit: int = 10) -> List[Tuple[str, float]]:
        """
        Search for documents matching the query.
        
        Args:
            query: Search query
            limit: Maximum number of results
            
        Returns:
            List of (doc_id, score) tuples
        """
        query_tokens = TextProcessor.tokenize(query)
        if not query_tokens:
            return []
        
        scores: Dict[str, float] = {}
        
        for doc_id in self.documents:
            doc_score = 0.0
            doc_tokens = set(self.documents[doc_id])
            
            for token in query_tokens:
                if token in doc_tokens:
                    doc_score += self._tfidf(doc_id, token)
            
            if doc_score > 0:
                scores[doc_id] = doc_score
        
        # Normalize scores
        if scores:
            max_score = max(scores.values())
            if max_score > 0:
                scores = {k: v / max_score for k, v in scores.items()}
        
        # Sort by score
        sorted_results = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        return sorted_results[:limit]


class BM25Search:
    """
    BM25 (Best Matching 25) search engine.
    
    BM25 is a probabilistic ranking function that improves upon TF-IDF
    by considering document length normalization.
    """
    
    def __init__(self, k1: float = 1.5, b: float = 0.75):
        """
        Initialize BM25 search engine.
        
        Args:
            k1: Term frequency saturation parameter
            b: Document length normalization parameter
        """
        self.k1 = k1
        self.b = b
        self.documents: Dict[str, List[str]] = {}
        self.document_freq: Dict[str, int] = Counter()
        self.term_freq: Dict[str, Counter] = {}
        self.doc_lengths: Dict[str, int] = {}
        self.avg_doc_length: float = 0.0
    
    def index(self, doc_id: str, content: str) -> None:
        """
        Index a document.
        
        Args:
            doc_id: Document ID
            content: Document content
        """
        tokens = TextProcessor.tokenize(content)
        self.documents[doc_id] = tokens
        self.term_freq[doc_id] = Counter(tokens)
        self.doc_lengths[doc_id] = len(tokens)
        
        # Update document frequency
        unique_terms = set(tokens)
        for term in unique_terms:
            self.document_freq[term] += 1
        
        # Update average document length
        total_length = sum(self.doc_lengths.values())
        self.avg_doc_length = total_length / len(self.doc_lengths) if self.doc_lengths else 0.0
    
    def remove(self, doc_id: str) -> None:
        """Remove a document from the index."""
        if doc_id not in self.documents:
            return
        
        tokens = self.documents[doc_id]
        unique_terms = set(tokens)
        
        for term in unique_terms:
            self.document_freq[term] -= 1
            if self.document_freq[term] <= 0:
                del self.document_freq[term]
        
        del self.documents[doc_id]
        del self.term_freq[doc_id]
        del self.doc_lengths[doc_id]
        
        # Update average document length
        if self.doc_lengths:
            total_length = sum(self.doc_lengths.values())
            self.avg_doc_length = total_length / len(self.doc_lengths)
        else:
            self.avg_doc_length = 0.0
    
    def _bm25_score(self, doc_id: str, term: str) -> float:
        """
        Calculate BM25 score for a term in a document.
        
        Args:
            doc_id: Document ID
            term: The term
            
        Returns:
            BM25 score
        """
        tf = self.term_freq.get(doc_id, Counter()).get(term, 0)
        if tf == 0:
            return 0.0
        
        df = self.document_freq.get(term, 0)
        n_docs = len(self.documents)
        
        if df == 0 or n_docs == 0:
            return 0.0
        
        # IDF component
        idf = log((n_docs - df + 0.5) / (df + 0.5) + 1)
        
        # TF component with document length normalization
        doc_length = self.doc_lengths.get(doc_id, 0)
        dl_ratio = doc_length / self.avg_doc_length if self.avg_doc_length > 0 else 1.0
        
        tf_component = (tf * (self.k1 + 1)) / (tf + self.k1 * (1 - self.b + self.b * dl_ratio))
        
        return idf * tf_component
    
    def search(self, query: str, limit: int = 10) -> List[Tuple[str, float]]:
        """
        Search for documents matching the query.
        
        Args:
            query: Search query
            limit: Maximum number of results
            
        Returns:
            List of (doc_id, score) tuples
        """
        query_tokens = TextProcessor.tokenize(query)
        if not query_tokens:
            return []
        
        scores: Dict[str, float] = {}
        
        for doc_id in self.documents:
            doc_score = 0.0
            doc_tokens = set(self.documents[doc_id])
            
            for token in query_tokens:
                if token in doc_tokens:
                    doc_score += self._bm25_score(doc_id, token)
            
            if doc_score > 0:
                scores[doc_id] = doc_score
        
        # Sort by score
        sorted_results = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        return sorted_results[:limit]


class HybridSearch:
    """
    Hybrid search engine combining TF-IDF and BM25.
    
    Provides the best of both worlds:
    - TF-IDF: Good for rare terms and long documents
    - BM25: Better for common terms and length normalization
    """
    
    def __init__(self, tfidf_weight: float = 0.4, bm25_weight: float = 0.6):
        """
        Initialize hybrid search engine.
        
        Args:
            tfidf_weight: Weight for TF-IDF scores
            bm25_weight: Weight for BM25 scores
        """
        self.tfidf = TFIDFSearch()
        self.bm25 = BM25Search()
        self.tfidf_weight = tfidf_weight
        self.bm25_weight = bm25_weight
    
    def index(self, doc_id: str, content: str) -> None:
        """Index a document in both engines."""
        self.tfidf.index(doc_id, content)
        self.bm25.index(doc_id, content)
    
    def remove(self, doc_id: str) -> None:
        """Remove a document from both engines."""
        self.tfidf.remove(doc_id)
        self.bm25.remove(doc_id)
    
    def search(
        self,
        query: str,
        limit: int = 10,
        tags: Optional[List[str]] = None,
        memories: Optional[Dict[str, Memory]] = None,
    ) -> List[SearchResult]:
        """
        Search for documents using hybrid scoring.
        
        Args:
            query: Search query
            limit: Maximum number of results
            tags: Optional tags to filter by
            memories: Dictionary of memory ID to Memory object
            
        Returns:
            List of SearchResult objects
        """
        # Get results from both engines
        tfidf_results = dict(self.tfidf.search(query, limit * 2))
        bm25_results = dict(self.bm25.search(query, limit * 2))
        
        # Combine scores
        all_doc_ids = set(tfidf_results.keys()) | set(bm25_results.keys())
        combined_scores: Dict[str, float] = {}
        
        for doc_id in all_doc_ids:
            tfidf_score = tfidf_results.get(doc_id, 0.0)
            bm25_score = bm25_results.get(doc_id, 0.0)
            
            # Normalize BM25 scores (they can be large)
            normalized_bm25 = bm25_score / 10.0 if bm25_score > 0 else 0.0
            
            combined = (
                self.tfidf_weight * tfidf_score +
                self.bm25_weight * min(normalized_bm25, 1.0)
            )
            
            # Apply tag filtering
            if tags and memories and doc_id in memories:
                memory = memories[doc_id]
                if not any(tag in memory.tags for tag in tags):
                    continue
            
            combined_scores[doc_id] = combined
        
        # Sort and create results
        sorted_results = sorted(combined_scores.items(), key=lambda x: x[1], reverse=True)
        
        results = []
        for doc_id, score in sorted_results[:limit]:
            if memories and doc_id in memories:
                memory = memories[doc_id]
                # Create highlights
                highlights = self._create_highlights(query, memory.content)
                
                results.append(SearchResult(
                    memory=memory,
                    score=score,
                    match_type="hybrid",
                    highlights=highlights,
                ))
        
        return results
    
    def _create_highlights(self, query: str, content: str, max_length: int = 100) -> List[str]:
        """
        Create highlighted snippets from content.
        
        Args:
            query: Search query
            content: Document content
            max_length: Maximum snippet length
            
        Returns:
            List of highlighted snippets
        """
        query_terms = set(TextProcessor.tokenize(query))
        if not query_terms:
            return []
        
        # Find sentences containing query terms
        sentences = re.split(r'[.!?]+', content)
        highlights = []
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
            
            sentence_lower = sentence.lower()
            if any(term in sentence_lower for term in query_terms):
                # Truncate if needed
                if len(sentence) > max_length:
                    sentence = sentence[:max_length] + "..."
                highlights.append(sentence)
                
                if len(highlights) >= 3:
                    break
        
        return highlights
