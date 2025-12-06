from dateutil import parser
from datetime import datetime
from typing import Dict, Any, Optional
import logging

# Setup logging
logging.basicConfig(level=logging.WARNING)
logger = logging.getLogger(__name__)


def validate_and_clean_extracted_data(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate and clean extracted CV data.
    
    Handles:
    - Missing fields
    - Type conversions
    - Date normalization
    - Duration calculation
    - Data consistency checks
    """
    
    # ========================================================================
    # 1. ENSURE REQUIRED FIELDS EXIST
    # ========================================================================
    required_fields = {
        'education': [],
        'experience': [],
        'publications': [],
        'awards': [],
        'Skills': [],
        'projects': []
    }
    
    for field, default_value in required_fields.items():
        if field not in data or data[field] is None:
            data[field] = default_value
            logger.info(f"Added missing field: {field}")
    
    # Handle lowercase 'skills' variant
    if 'skills' in data and data['skills']:
        if not data['Skills']:
            data['Skills'] = data['skills']
        data.pop('skills', None)
    
    # ========================================================================
    # 2. CLEAN EDUCATION ENTRIES
    # ========================================================================
    for i, edu in enumerate(data['education']):
        # Clean GPA
        edu['gpa'] = _clean_gpa(edu.get('gpa'), edu.get('scale', 4.0))
        
        # Clean scale
        edu['scale'] = _clean_scale(edu.get('scale'))
        
        # Normalize dates
        edu['start'] = _normalize_year(edu.get('start'))
        edu['end'] = _normalize_year(edu.get('end'))
        
        # Validate GPA within scale
        if edu['gpa'] and edu['scale'] and edu['gpa'] > edu['scale']:
            logger.warning(f"Education[{i}]: GPA {edu['gpa']} exceeds scale {edu['scale']}, capping")
            edu['gpa'] = edu['scale']
        
        # Extract field from degree if missing
        if not edu.get('field') and edu.get('degree'):
            edu['field'] = _extract_field_from_degree(edu['degree'])
    
    # ========================================================================
    # 3. CLEAN EXPERIENCE ENTRIES
    # ========================================================================
    for i, exp in enumerate(data['experience']):
        # Normalize dates
        exp['start'] = _normalize_date(exp.get('start'))
        exp['end'] = _normalize_date_with_present(exp.get('end'))
        
        # Calculate duration if missing
        if not exp.get('duration_months'):
            exp['duration_months'] = _calculate_duration(exp['start'], exp['end'])
        else:
            exp['duration_months'] = _clean_integer(exp['duration_months'], min_val=0)
        
        # Validate start < end
        if exp['start'] and exp['end'] and exp['end'] != 'Present':
            if not _is_date_valid(exp['start'], exp['end']):
                logger.warning(f"Experience[{i}]: Start date after end date, swapping")
                exp['start'], exp['end'] = exp['end'], exp['start']
    
    # ========================================================================
    # 4. CLEAN PUBLICATIONS
    # ========================================================================
    for i, pub in enumerate(data['publications']):
        pub['year'] = _clean_year(pub.get('year'))
        
        # Ensure authors is a list
        if 'authors' in pub and not isinstance(pub['authors'], list):
            pub['authors'] = [pub['authors']] if pub['authors'] else []
        
        # Normalize type
        if pub.get('type'):
            pub['type'] = _normalize_pub_type(pub['type'])
    
    # ========================================================================
    # 5. CLEAN AWARDS
    # ========================================================================
    for i, award in enumerate(data['awards']):
        award['year'] = _clean_year(award.get('year'))
        
        # Normalize type
        if award.get('type'):
            award['type'] = _normalize_award_type(award['type'])
    
    # ========================================================================
    # 6. CLEAN PROJECTS
    # ========================================================================
    for i, proj in enumerate(data.get('projects', [])):
        proj['year'] = _clean_year(proj.get('year'))
        
        # Normalize dates if present
        if 'start' in proj:
            proj['start'] = _normalize_date(proj.get('start'))
        if 'end' in proj:
            proj['end'] = _normalize_date_with_present(proj.get('end'))
    
    # ========================================================================
    # 7. CLEAN SKILLS
    # ========================================================================
    if data['Skills']:
        # Remove duplicates, strip whitespace, remove empty strings
        data['Skills'] = list(set(
            skill.strip() for skill in data['Skills'] 
            if skill and isinstance(skill, str) and skill.strip()
        ))
    
    return data


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def _clean_gpa(gpa: Any, scale: float = 4.0) -> Optional[float]:
    """Clean and validate GPA value"""
    if not gpa:
        return None
    try:
        gpa_float = float(gpa)
        # Basic sanity check
        if gpa_float < 0 or gpa_float > 10:  # Allow up to 10.0 scale
            logger.warning(f"Invalid GPA value: {gpa_float}, setting to None")
            return None
        return round(gpa_float, 2)
    except (ValueError, TypeError):
        logger.warning(f"Could not convert GPA '{gpa}' to float")
        return None


def _clean_scale(scale: Any) -> float:
    """Clean GPA scale value"""
    if not scale:
        return 4.0
    try:
        scale_float = float(scale)
        # Common scales: 4.0, 5.0, 10.0, 100
        if scale_float not in [4.0, 5.0, 10.0, 100.0]:
            logger.warning(f"Unusual scale value: {scale_float}, defaulting to 4.0")
            return 4.0
        return scale_float
    except (ValueError, TypeError):
        return 4.0


def _clean_integer(value: Any, min_val: int = 0, max_val: int = 1000) -> Optional[int]:
    """Clean and validate integer value"""
    if not value:
        return None
    try:
        int_val = int(value)
        if int_val < min_val or int_val > max_val:
            logger.warning(f"Integer {int_val} out of range [{min_val}, {max_val}]")
            return None
        return int_val
    except (ValueError, TypeError):
        logger.warning(f"Could not convert '{value}' to integer")
        return None


def _clean_year(year: Any) -> Optional[int]:
    """Clean year value"""
    if not year:
        return None
    try:
        year_int = int(year)
        current_year = datetime.now().year
        if year_int < 1950 or year_int > current_year + 5:
            logger.warning(f"Invalid year: {year_int}")
            return None
        return year_int
    except (ValueError, TypeError):
        logger.warning(f"Could not convert year '{year}' to integer")
        return None


def _normalize_year(year_str: Any) -> Optional[str]:
    """Normalize year string to YYYY format"""
    if not year_str:
        return None
    
    year_str = str(year_str).strip()
    
    # Handle "Present", "Current", etc.
    if year_str.lower() in ['present', 'current', 'ongoing']:
        return 'Present'
    
    # Extract 4-digit year
    try:
        # Try direct conversion
        year_int = int(year_str)
        if 1950 <= year_int <= 2030:
            return str(year_int)
    except ValueError:
        pass
    
    # Try parsing as date
    try:
        dt = parser.parse(year_str, fuzzy=True)
        return str(dt.year)
    except:
        logger.warning(f"Could not parse year: {year_str}")
        return None


def _normalize_date(date_str: Any) -> Optional[str]:
    """Normalize date to YYYY-MM format"""
    if not date_str:
        return None
    
    date_str = str(date_str).strip()
    
    # Already in correct format
    if len(date_str) == 7 and date_str[4] == '-':
        return date_str
    
    try:
        dt = parser.parse(date_str, fuzzy=True)
        return dt.strftime("%Y-%m")
    except:
        logger.warning(f"Could not parse date: {date_str}")
        return None


def _normalize_date_with_present(date_str: Any) -> Optional[str]:
    """Normalize date, handling 'Present'"""
    if not date_str:
        return None
    
    date_str = str(date_str).strip()
    
    # Handle Present/Current
    if date_str.lower() in ['present', 'current', 'ongoing', 'now']:
        return 'Present'
    
    return _normalize_date(date_str)


def _calculate_duration(start: Optional[str], end: Optional[str]) -> Optional[int]:
    """Calculate duration in months between two dates"""
    if not start or not end:
        return None
    
    try:
        # Handle "Present" as current date
        if end == 'Present':
            end_date = datetime.now()
        else:
            end_date = parser.parse(end)
        
        start_date = parser.parse(start)
        
        # Calculate months
        months = (end_date.year - start_date.year) * 12 + (end_date.month - start_date.month)
        
        # Sanity check
        if months < 0:
            logger.warning(f"Negative duration calculated: {start} to {end}")
            return 0
        if months > 600:  # 50 years
            logger.warning(f"Unusually long duration: {months} months")
            return None
        
        return months
        
    except Exception as e:
        logger.warning(f"Could not calculate duration: {start} to {end}. Error: {e}")
        return None


def _is_date_valid(start: str, end: str) -> bool:
    """Check if start date is before end date"""
    try:
        start_date = parser.parse(start)
        end_date = parser.parse(end) if end != 'Present' else datetime.now()
        return start_date <= end_date
    except:
        return True  # Can't validate, assume valid


def _extract_field_from_degree(degree: str) -> Optional[str]:
    """Extract field of study from degree name"""
    # Common patterns: "BS in Computer Science", "Bachelor of Science in CS"
    if not degree:
        return None
    
    degree_lower = degree.lower()
    
    # Common fields
    field_keywords = {
        'computer science': 'Computer Science',
        'cs': 'Computer Science',
        'engineering': 'Engineering',
        'business': 'Business Administration',
        'mathematics': 'Mathematics',
        'physics': 'Physics',
        'biology': 'Biology',
        'chemistry': 'Chemistry',
    }
    
    for keyword, field in field_keywords.items():
        if keyword in degree_lower:
            return field
    
    return None


def _normalize_pub_type(pub_type: str) -> str:
    """Normalize publication type"""
    if not pub_type:
        return 'unknown'
    
    type_map = {
        'conf': 'conference',
        'conference': 'conference',
        'journal': 'journal',
        'workshop': 'workshop',
        'arxiv': 'preprint',
        'preprint': 'preprint',
        'poster': 'poster',
    }
    
    pub_type_lower = pub_type.lower().strip()
    return type_map.get(pub_type_lower, pub_type_lower)


def _normalize_award_type(award_type: str) -> str:
    """Normalize award type"""
    if not award_type:
        return 'honor'
    
    type_map = {
        'cert': 'certification',
        'certificate': 'certification',
        'certification': 'certification',
        'fellowship': 'fellowship',
        'scholarship': 'scholarship',
        'honor': 'honor',
        'best paper': 'best_paper',
        'competition': 'honor',
    }
    
    award_type_lower = award_type.lower().strip()
    
    for key, value in type_map.items():
        if key in award_type_lower:
            return value
    
    return 'honor'