from pdfminer.high_level import extract_text
from .regex_rules import RegexRules
import re

class PDFExtractor:
    @staticmethod
    def extract_text(file_path):
        """Extract all text from PDF file."""
        try:
            text = extract_text(file_path)
            return text
        except Exception as e:
            raise Exception(f"Error extracting PDF text: {str(e)}")
    
    @staticmethod
    def extract_deadlines(file_path):
        """Extract structured deadlines from PDF with Context Awareness."""
        try:
            text = PDFExtractor.extract_text(file_path)
            deadlines = []
            
            # Split text into lines and remove completely empty lines
            # This ensures lines[i-1] is actually the previous text, not an empty gap
            lines = [line.strip() for line in text.split('\n') if line.strip()]
            
            for i, line in enumerate(lines):
                
                # 1. Check if the CURRENT line contains a valid date
                dates = RegexRules.extract_dates(line)
                
                if dates:
                    for date_str in dates:
                        parsed_date = RegexRules.parse_date_string(date_str)
                        
                        if parsed_date:
                            # --- LOGIC TO FIX TITLE (Look Backwards) ---
                            # Default title is the current line (fallback)
                            title = line
                            
                            # If we are not on the first line, check the PREVIOUS line
                            if i > 0:
                                prev_line = lines[i-1]
                                # Only use previous line if it's NOT just a "Dates:" header
                                if "Deadlines" not in prev_line and "Dates" not in prev_line:
                                    title = prev_line

                            # Clean the title: Remove bullets (*, o, -) and leading non-letters
                            title = re.sub(r'^[\W_]+', '', title).strip()

                            # --- LOGIC TO FIX TYPE (Look Forward & Keywords) ---
                            # First, ask RegexRules to check keywords in the TITLE (e.g., "Midterm Exam")
                            deadline_type = RegexRules.identify_deadline_type(title)
                            
                            # If RegexRules returned "Other", check the NEXT line for "Category:"
                            if deadline_type == 'Other' and i + 1 < len(lines):
                                next_line = lines[i+1]
                                if "Category:" in next_line:
                                    # Extract text after "Category:"
                                    deadline_type = next_line.replace("Category:", "").strip()
                            
                            # Create the final object
                            deadline_obj = {
                                'title': title[:100], 
                                'due_date': parsed_date,
                                'type': deadline_type,
                                'source': 'Auto-Parsed'
                            }
                            deadlines.append(deadline_obj)
            
            return deadlines
            
        except Exception as e:
            raise Exception(f"Error extracting deadlines: {str(e)}")