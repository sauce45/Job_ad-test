# Chat Flow: Tesco Career Coach MVP

## Overview

The chat uses a deterministic 6-question guided flow. Each question has predefined options displayed as chips/buttons. Answers map to a user profile with work-style dimension scores, which are then matched against enriched role data.

## Question Flow

### Q1: Work Type Interest
"What type of work interests you most?"
- Helping customers → high people_facing
- Organising and operations → high operational
- Working with data or technology → high analytical
- Leading and managing people → high leadership
- Food and hospitality → balanced people_facing + operational
- Not sure yet → keep defaults

### Q2: Recent Experience
"What best describes your recent experience?"
- Retail or customer service → infer Customer Service, Sales strengths
- Admin or office support → infer Organisation, IT Systems strengths
- Operations or logistics → infer Stock Management, Organisation strengths
- Food service or hospitality → infer Food Preparation, H&S strengths
- Technology or data → infer Technical Skills, Problem Solving strengths
- Team leadership or management → infer Leadership, Team Work strengths
- Something else entirely → no inferences

### Q3: Career Goal
"What are you looking for right now?"
- Best fit for my current skills → change_appetite = similar
- A small step into a new area → change_appetite = adjacent
- A bigger career change → change_appetite = stretch
- I'm exploring — show me everything → change_appetite = stretch

### Q4: Priority
"Which matters most to you right now?"
- Stability and security
- Career progression → boost leadership_pref
- Flexibility and work-life balance
- Learning new skills → boost analytical_pref
- Finding a better fit

### Q5: People Preference
"How much do you enjoy working with people?"
- Love it → people_facing = 0.9
- Happy with some, but not all day → people_facing = 0.5
- Prefer working independently → people_facing = 0.2

### Q6: Seniority Preference
"What level of role are you looking for?"
- Entry level
- Experienced / mid-level
- Senior or specialist
- Leadership or management → boost leadership_pref
- Open to any level

## Profile to Recommendation Mapping

After all 6 questions, the user profile contains:
- 4 work-style dimension preferences (0-1 floats)
- Experience area (used to prefer matching role families)
- Change appetite (similar/adjacent/stretch)
- Seniority preference
- Inferred strengths list

The recommender scores all enriched roles using:
1. Cosine similarity on dimensions (60% weight)
2. Skill overlap between inferred strengths and role skills (40% weight)
3. Boosts for matching family and seniority

Results are categorized into best_fit, adjacent, and future_path.
