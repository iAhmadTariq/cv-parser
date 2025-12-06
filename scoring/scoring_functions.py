from config.load_config import load_config
config = load_config()
def score_education_updated(education_list, config):
    """
    Score education - handles missing GPA, unknown universities gracefully.
    """
    if not education_list or len(education_list) == 0:
        # Even with no education data, give some base score
        return 30.0  # Base score (assumes high school minimum)
    subweights = config['subweights']['education']
    degree_scores = config['degree_scores']
    university_mapping = config.get('university_mapping', {})
    university_tiers = config['university_tiers']
    policies = config['policies']
    # Find highest degree
    best_degree_score = 0
    best_education = None
    for edu in education_list:
        degree = edu.get('degree', '')
        score = degree_scores.get(degree, 50)  # Default 50
        if score > best_degree_score:
            best_degree_score = score
            best_education = edu
    if not best_education:
        return 30.0
    # 1. Degree score
    degree_score = best_degree_score
    # 2. GPA score (handle missing gracefully)
    gpa = best_education.get('gpa')
    scale = best_education.get('scale', 4.0)
    if gpa and scale and gpa > 0:
        gpa_score = (gpa / scale) * 100
    else:
        # Missing GPA - give average score with small penalty
        gpa_score = 65 * (1 - policies.get('missing_gpa_penalty', 0.05))
    # 3. University score (don't penalize unknowns too much)
    university = best_education.get('university', '').strip()
    tier = university_mapping.get(university, 'unknown')
    university_score = university_tiers.get(tier, university_tiers['unknown'])
    # 4. Calculate weighted score
    education_score = (
        degree_score * subweights['degree_level'] +
        gpa_score * subweights['gpa'] +
        university_score * subweights['university_tier']
    )
    return round(education_score, 2)
def score_skills_updated(skills_list, config):
    """
    Score skills - considers count, technical depth, and relevance.
    """
    if not skills_list or len(skills_list) == 0:
        return 0.0
    subweights = config['subweights']['skills']
    preferred_skills = config['policies'].get('preferred_skills', [])
    advanced_skills = config.get('advanced_technical_skills', [])
    bonus_per_skill = config['policies'].get('skill_match_bonus_per_skill', 0.02)
    # 1. Score by count (diminishing returns after 20 skills)
    count = len(skills_list)
    if count <= 10:
        count_score = count * 8  # 1-10 skills: 8 points each
    elif count <= 20:
        count_score = 80 + (count - 10) * 2  # 11-20: 2 points each
    else:
        count_score = 100  # Cap at 100
    # 2. Technical depth (how many advanced skills)
    advanced_count = 0
    for skill in skills_list:
        skill_lower = skill.lower()
        for adv_skill in advanced_skills:
            if adv_skill.lower() in skill_lower:
                advanced_count += 1
                break
    depth_score = min(advanced_count * 15, 100)  # 15 points per advanced skill
    # 3. Relevance (matching preferred skills)
    match_count = 0
    for skill in skills_list:
        skill_lower = skill.lower()
        for pref_skill in preferred_skills:
            if pref_skill.lower() in skill_lower:
                match_count += 1
                break
    relevance_score = min(match_count * 10, 100)  # 10 points per match
    # 4. Calculate weighted score
    skills_score = (
        count_score * subweights['count'] +
        depth_score * subweights['technical_depth'] +
        relevance_score * subweights['relevance']
    )
    return round(skills_score, 2)
def score_experience(experience_list, config):
    """
    Score work experience - NOW HANDLES missing/None titles safely!
    """
    if not experience_list or len(experience_list) == 0:
        return 0.0
    subweights = config['subweights']['experience']
    policies = config['policies']
    seniority_scores = config['seniority_scores']
    # 1. Calculate total duration
    total_months = 0
    for exp in experience_list:
        months = exp.get('duration_months', 0)
        if months:
            total_months += months
    years = total_months / 12
    duration_score = min(years * 10, 100)
    if total_months >= policies['min_months_experience_for_bonus']:
        duration_score = min(duration_score * (1 + policies['experience_bonus']), 100)
    # 2. Score seniority - FIXED to handle None titles
    max_seniority = 0
    for exp in experience_list:
        title = exp.get('title')
        # SAFETY CHECK - handle None or empty titles
        if not title:
            continue
        title_lower = str(title).lower()  # Convert to string safely
        for keyword, score in seniority_scores.items():
            if keyword.lower() in title_lower:
                max_seniority = max(max_seniority, score)
                break
    if max_seniority == 0:
        max_seniority = 50  # Default for unknown titles
    # 3. Score domain relevance - FIXED to handle None domains
    preferred_domain = policies.get('preferred_domain', '').lower()
    domain_match = False
    for exp in experience_list:
        domain = exp.get('domain')
        # SAFETY CHECK - handle None domains
        if not domain:
            continue
        domain_lower = str(domain).lower()
        if preferred_domain in domain_lower:
            domain_match = True
            break
    relevance_score = 80 if domain_match else 50
    if domain_match:
        relevance_score += policies['domain_match_bonus'] * 100
        relevance_score = min(relevance_score, 100)
    # 4. Calculate weighted experience score
    experience_score = (
        duration_score * subweights['duration'] +
        max_seniority * subweights['seniority'] +
        relevance_score * subweights['relevance']
    )
    return round(experience_score, 2)
def score_publications_updated(publications_list, config):
    """
    Score publications - returns 0 if none (NO PENALTY).
    This is a BONUS category for researchers.
    """
    if not publications_list or len(publications_list) == 0:
        # NO PENALTY - just return 0
        # The weight is only 10% so this won't hurt industry professionals
        return 0.0
    subweights = config['subweights']['publications']
    venue_scores = config.get('venue_scores', {})
    policies = config['policies']
    # 1. Score by count
    import math
    count = len(publications_list)
    count_score = min(math.log(count + 1) * 35, 100)
    # 2. Author position score
    first_author_count = 0
    for pub in publications_list:
        pos = str(pub.get('author_position', '')).lower()
        if 'first' in pos or pos == '1':
            first_author_count += 1
    if count > 0:
        first_author_ratio = first_author_count / count
        author_position_score = first_author_ratio * 100
        if first_author_count > 0:
            bonus = policies.get('first_author_bonus', 0.1)
            author_position_score = min(author_position_score * (1 + bonus), 100)
    else:
        author_position_score = 0
    # 3. Venue quality
    venue_total = 0
    for pub in publications_list:
        venue = pub.get('venue', 'unknown')
        venue_total += venue_scores.get(venue, 50)
    venue_quality_score = venue_total / count if count > 0 else 0
    # 4. Calculate weighted score
    publications_score = (
        count_score * subweights['count'] +
        author_position_score * subweights['author_position'] +
        venue_quality_score * subweights['venue_quality']
    )
    return round(publications_score, 2)
def score_awards(awards_list, config):
    if not awards_list or len(awards_list) == 0:
        return 0.0
    # Simple scoring: 20 points per award, cap at 100
    score = min(len(awards_list) * 20, 100)
    return score
