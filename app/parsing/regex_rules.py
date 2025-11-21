import re
from datetime import datetime

class RegexRules:
    # Date patterns: MM/DD/YYYY, MM-DD-YYYY, Month DD, YYYY
    DATE_PATTERNS = [
        r'(\d{1,2})[/-](\d{1,2})[/-](\d{2,4})',  # MM/DD/YYYY or MM-DD-YYYY
        r'(January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+(\d{1,2}),?\s+(\d{4})',  # Month DD, YYYY
        r'(\d{1,2})\s+(January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+(\d{4})',  # DD Month YYYY
    ]
    
    # Time patterns: HH:MM AM/PM, HH:MM (24-hour)
    TIME_PATTERNS = [
        r'(\d{1,2}):(\d{2})\s*(AM|PM|am|pm)',  # HH:MM AM/PM
        r'(\d{1,2}):(\d{2})',  # HH:MM (24-hour)
    ]
    
    # Deadline keywords
    DEADLINE_KEYWORDS = {
        'exam': ['exam', 'midterm', 'final', 'test', 'quiz'],
        'assignment': ['assignment', 'homework', 'hw', 'project', 'paper'],
        'submission': ['submit', 'submission', 'due', 'deadline'],
    }
    
    @staticmethod
    def extract_dates(text):
        """Extract all dates from text."""
        dates = []
        for pattern in RegexRules.DATE_PATTERNS:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                dates.append(match.group(0))
        return dates
    
    @staticmethod
    def extract_times(text):
        """Extract all times from text."""
        times = []
        for pattern in RegexRules.TIME_PATTERNS:
            matches = re.finditer(pattern, text)
            for match in matches:
                times.append(match.group(0))
        return times
    
    @staticmethod
    def identify_deadline_type(text):
        """Identify deadline type based on keywords."""
        text_lower = text.lower()
        for deadline_type, keywords in RegexRules.DEADLINE_KEYWORDS.items():
            if any(keyword in text_lower for keyword in keywords):
                return deadline_type.capitalize()
        return 'Other'
    
    @staticmethod
    def parse_date_string(date_str):
        """Convert date string to datetime object."""
        date_formats = [
            '%m/%d/%Y', '%m-%d-%Y', '%m/%d/%y', '%m-%d-%y',
            '%B %d, %Y', '%b %d, %Y', '%d %B %Y', '%d %b %Y',
            '%B %d %Y', '%b %d %Y',
        ]
        for fmt in date_formats:
            try:
                return datetime.strptime(date_str, fmt)
            except ValueError:
                continue
        return None
