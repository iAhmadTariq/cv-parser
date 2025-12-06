from config.load_config import load_config
from scoring.scoring_functions import (
    score_education_updated,
    score_experience,
    score_awards,
    score_skills_updated,
    score_publications_updated
)
config = load_config()
def calculate_cv_score(cv_data, config=config):
    # Get main weights
    weights = config['weights']
    # SAFELY get data - convert None to empty list
    education_data = cv_data.get('education') or []
    experience_data = cv_data.get('experience') or []
    publications_data = cv_data.get('publications') or []
    awards_data = cv_data.get('awards') or []
    skills_data = cv_data.get('Skills') or cv_data.get('skills') or []  # Handle both cases
    # Calculate sub-scores for each section
    education_score = score_education_updated(education_data, config)
    experience_score = score_experience(experience_data, config)
    publications_score = score_publications_updated(publications_data, config)
    awards_score = score_awards(awards_data, config)
    skills_score = score_skills_updated(skills_data, config)
    # Calculate weighted total (out of 100)
    total_score = (
        education_score * weights['education'] +
        experience_score * weights['experience'] +
        publications_score * weights['publications'] +
        awards_score * weights['awards'] +
        skills_score * weights['skills']
    )
    # Create detailed breakdown
    result = {
        'total_score': round(total_score, 2),
        'breakdown': {
            'education': {
                'score': round(education_score, 2),
                'weight': weights['education'],
                'weighted_contribution': round(education_score * weights['education'], 2)
            },
            'experience': {
                'score': round(experience_score, 2),
                'weight': weights['experience'],
                'weighted_contribution': round(experience_score * weights['experience'], 2)
            },
            'publications': {
                'score': round(publications_score, 2),
                'weight': weights['publications'],
                'weighted_contribution': round(publications_score * weights['publications'], 2)
            },
            'awards': {
                'score': round(awards_score, 2),
                'weight': weights['awards'],
                'weighted_contribution': round(awards_score * weights['awards'], 2)
            },
            'skills': {
                'score': round(skills_score, 2),
                'weight': weights['skills'],
                'weighted_contribution': round(skills_score * weights['skills'], 2)
            }
        },
        'counts': {
            'education_entries': len(education_data),
            'experience_entries': len(experience_data),
            'publications': len(publications_data),
            'awards': len(awards_data),
            'skills': len(skills_data)
        }
    }
    return result