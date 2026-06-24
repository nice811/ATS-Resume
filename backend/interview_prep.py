"""
AI Interview Preparation Module
Stage 4 Feature: AI-driven interview preparation

Features:
- Predict interview questions (behavioral, technical, situational)
- Generate STAR response examples based on resume
- Mock interview simulation with feedback
"""

import random
from typing import Dict, List, Any, Optional
from models import ResumeData


class InterviewPreparer:
    """AI Interview Preparation Engine"""
    
    # Behavioral question templates by category
    BEHAVIORAL_QUESTIONS = {
        'leadership': [
            'Tell me about a time when you led a team through a challenging project.',
            'Describe a situation where you had to motivate team members who were struggling.',
            'How do you handle conflicts within your team?',
            'Give an example of when you took initiative without being asked.',
            'Tell me about a time you had to make a difficult decision as a leader.',
        ],
        'problem_solving': [
            'Describe a complex problem you solved at work. What was your approach?',
            'Tell me about a time when you faced an unexpected obstacle. How did you handle it?',
            'Give an example of when you used data to solve a problem.',
            'Describe a situation where you had to think creatively to find a solution.',
            'Tell me about a time when you had to prioritize multiple urgent issues.',
        ],
        'communication': [
            'How do you explain technical concepts to non-technical stakeholders?',
            'Describe a time when you had to persuade someone to change their viewpoint.',
            'Tell me about a situation where clear communication prevented a problem.',
            'Give an example of how you handle feedback or criticism.',
            'Describe how you communicate project updates to different audiences.',
        ],
        'adaptability': [
            'Tell me about a time when you had to adapt to a significant change at work.',
            'Describe a situation where you had to learn a new skill quickly.',
            'How do you handle working in a rapidly changing environment?',
            'Give an example of when you had to adjust your approach mid-project.',
            'Tell me about a time when you worked outside your comfort zone.',
        ],
        'teamwork': [
            'Describe a time when you collaborated with a difficult colleague.',
            'How do you contribute to team success?',
            'Tell me about a project where teamwork was essential.',
            'Give an example of when you helped a teammate who was struggling.',
            'Describe how you handle disagreements with team members.',
        ],
        'achievement': [
            'What is your greatest professional achievement?',
            'Describe a project you completed that exceeded expectations.',
            'Tell me about a time when you went above and beyond.',
            'What accomplishment are you most proud of and why?',
            'Describe how you achieved a challenging goal.',
        ],
    }
    
    # Technical question templates by job category
    TECHNICAL_QUESTIONS = {
        'frontend': [
            'Explain the difference between React and Vue. When would you choose one over the other?',
            'What is the Virtual DOM and why is it important?',
            'How do you optimize web application performance?',
            'Explain CSS flexbox and grid layouts.',
            'What are the key principles of responsive design?',
            'How do you handle state management in large applications?',
            'Explain the concept of component lifecycle.',
            'What is TypeScript and why would you use it?',
            'How do you implement lazy loading in a web application?',
            'Explain the difference between SPA and traditional web applications.',
        ],
        'backend': [
            'Explain RESTful API design principles.',
            'What is the difference between SQL and NoSQL databases?',
            'How do you handle database connection pooling?',
            'Explain microservices architecture and its benefits.',
            'How do you implement caching strategies?',
            'What is the CAP theorem?',
            'Explain how you would design a high-concurrency system.',
            'What are the key considerations for API security?',
            'How do you handle asynchronous operations in your backend?',
            'Explain the difference between monolithic and distributed architectures.',
        ],
        'fullstack': [
            'How do you design the architecture for a full-stack application?',
            'Explain the data flow from frontend to backend.',
            'How do you handle authentication across the full stack?',
            'What considerations do you make for scalability?',
            'How do you ensure consistency between frontend and backend?',
        ],
        'data': [
            'Explain the difference between supervised and unsupervised learning.',
            'How do you handle missing data in a dataset?',
            'What is feature engineering and why is it important?',
            'Explain the concept of overfitting and how to prevent it.',
            'How do you evaluate model performance?',
            'What is the difference between classification and regression?',
            'Explain common data visualization techniques.',
            'How do you handle large datasets efficiently?',
        ],
        'product': [
            'How do you prioritize features in a product roadmap?',
            'Explain your approach to user research.',
            'How do you measure product success?',
            'What is the difference between B2B and B2C product management?',
            'How do you handle stakeholder conflicts?',
            'Explain the concept of MVP (Minimum Viable Product).',
            'How do you gather and analyze user feedback?',
        ],
        'design': [
            'Explain your design process from concept to final product.',
            'How do you balance aesthetics with usability?',
            'What is the difference between UI and UX design?',
            'How do you conduct user testing?',
            'Explain the importance of design systems.',
            'How do you handle design feedback and iterations?',
        ],
    }
    
    # Situational question templates
    SITUATIONAL_QUESTIONS = [
        'If you were given a project with unclear requirements, how would you proceed?',
        'How would you handle a situation where a deadline is approaching but the project is not ready?',
        'What would you do if you discovered a critical bug right before a release?',
        'How would you approach a project where you have limited experience with the technology?',
        'If you disagreed with your manager\'s technical decision, how would you handle it?',
        'What would you do if a team member was not contributing to a project?',
        'How would you handle multiple high-priority requests from different stakeholders?',
        'What would you do if you realized you made a mistake that affected the project?',
        'How would you approach learning a completely new domain for a project?',
        'If you had to choose between quality and speed, how would you decide?',
    ]
    
    # STAR response templates
    STAR_TEMPLATE = {
        'situation': 'Describe the context and background of the situation.',
        'task': 'Explain what you were responsible for or what goal you needed to achieve.',
        'action': 'Detail the specific steps you took to address the situation.',
        'result': 'Share the outcome, including quantifiable results if possible.',
    }
    
    def generate_interview_questions(
        self, resume: ResumeData, target_position: str = '', 
        question_types: List[str] = None, count_per_type: int = 3
    ) -> Dict[str, Any]:
        """
        Generate interview questions based on resume and target position
        
        Args:
            resume: ResumeData object
            target_position: Target job position
            question_types: Types of questions to generate ['behavioral', 'technical', 'situational']
            count_per_type: Number of questions per type
            
        Returns:
            Dict with categorized questions and suggestions
        """
        if question_types is None:
            question_types = ['behavioral', 'technical', 'situational']
        
        result = {
            'behavioral': [],
            'technical': [],
            'situational': [],
            'custom_based_on_resume': [],
            'tips': self._get_interview_tips(),
        }
        
        # Generate behavioral questions
        if 'behavioral' in question_types:
            categories = list(self.BEHAVIORAL_QUESTIONS.keys())
            selected_categories = random.sample(categories, min(3, len(categories)))
            for cat in selected_categories:
                questions = random.sample(
                    self.BEHAVIORAL_QUESTIONS[cat],
                    min(count_per_type, len(self.BEHAVIORAL_QUESTIONS[cat]))
                )
                result['behavioral'].extend([
                    {'question': q, 'category': cat, 'type': 'behavioral'}
                    for q in questions
                ])
        
        # Generate technical questions based on position
        if 'technical' in question_types:
            job_category = self._detect_job_category(target_position or resume.title)
            if job_category and job_category in self.TECHNICAL_QUESTIONS:
                questions = random.sample(
                    self.TECHNICAL_QUESTIONS[job_category],
                    min(count_per_type, len(self.TECHNICAL_QUESTIONS[job_category]))
                )
                result['technical'] = [
                    {'question': q, 'category': job_category, 'type': 'technical'}
                    for q in questions
                ]
            else:
                # Default to frontend if can't detect
                default_cat = 'frontend'
                questions = random.sample(
                    self.TECHNICAL_QUESTIONS[default_cat],
                    min(count_per_type, len(self.TECHNICAL_QUESTIONS[default_cat]))
                )
                result['technical'] = [
                    {'question': q, 'category': default_cat, 'type': 'technical'}
                    for q in questions
                ]
        
        # Generate situational questions
        if 'situational' in question_types:
            questions = random.sample(
                self.SITUATIONAL_QUESTIONS,
                min(count_per_type, len(self.SITUATIONAL_QUESTIONS))
            )
            result['situational'] = [
                {'question': q, 'category': 'general', 'type': 'situational'}
                for q in questions
            ]
        
        # Generate custom questions based on resume content
        custom_questions = self._generate_resume_specific_questions(resume)
        result['custom_based_on_resume'] = custom_questions
        
        return result
    
    def _detect_job_category(self, position: str) -> Optional[str]:
        """Detect job category from position title"""
        if not position:
            return None
        position_lower = position.lower()
        
        keywords_map = {
            'frontend': ['前端', 'frontend', 'front-end', 'web前端', 'react', 'vue', 'angular'],
            'backend': ['后端', 'backend', 'back-end', 'java', 'python', 'golang', '服务端'],
            'fullstack': ['全栈', 'fullstack', 'full-stack'],
            'data': ['数据', 'data', '分析', 'analyst', '算法', 'algorithm', '机器学习', 'ml'],
            'product': ['产品', 'product', 'pm', '产品经理'],
            'design': ['设计', 'design', 'ui', 'ux', '视觉'],
        }
        
        for category, keywords in keywords_map.items():
            for kw in keywords:
                if kw in position_lower:
                    return category
        return None
    
    def _generate_resume_specific_questions(self, resume: ResumeData) -> List[Dict]:
        """Generate questions specific to the resume content"""
        questions = []
        
        # Questions based on work experience
        for work in resume.work_experience:
            if work.company and work.position:
                questions.append({
                    'question': f"Tell me about your experience at {work.company} as a {work.position}. What were your main responsibilities?",
                    'category': 'experience',
                    'type': 'custom',
                    'source': 'work_experience'
                })
            
            if work.achievements and len(work.achievements) > 0:
                questions.append({
                    'question': f"You mentioned an achievement: '{work.achievements[0][:50]}...' Can you elaborate on how you achieved this?",
                    'category': 'achievement',
                    'type': 'custom',
                    'source': 'achievements'
                })
        
        # Questions based on projects
        for proj in resume.projects:
            if proj.name:
                questions.append({
                    'question': f"Tell me about your project '{proj.name}'. What was your role and what did you learn?",
                    'category': 'project',
                    'type': 'custom',
                    'source': 'projects'
                })
            
            if proj.technologies and len(proj.technologies) > 0:
                tech_str = ', '.join(proj.technologies[:3])
                questions.append({
                    'question': f"You used {tech_str} in your project. What challenges did you face with these technologies?",
                    'category': 'technical',
                    'type': 'custom',
                    'source': 'technologies'
                })
        
        # Questions based on skills
        if resume.skills:
            for skill_cat in resume.skills[:2]:
                if skill_cat.items:
                    questions.append({
                        'question': f"How have you applied your {skill_cat.category} skills ({', '.join(skill_cat.items[:3])}) in real projects?",
                        'category': 'skills',
                        'type': 'custom',
                        'source': 'skills'
                    })
        
        return questions[:5]  # Limit to 5 custom questions
    
    def _get_interview_tips(self) -> List[str]:
        """Get general interview preparation tips"""
        return [
            'Research the company and role thoroughly before the interview.',
            'Prepare 3-5 STAR stories from your experience for behavioral questions.',
            'Practice explaining your technical decisions and trade-offs.',
            'Be ready to discuss both your successes and lessons from failures.',
            'Prepare questions to ask the interviewer about the role and team.',
            'Review your resume and be ready to elaborate on any item.',
            'Practice your answers but keep them natural, not scripted.',
            'Use specific examples and quantifiable results whenever possible.',
        ]
    
    def generate_star_response(
        self, resume: ResumeData, question: str, 
        experience_type: str = 'work'
    ) -> Dict[str, Any]:
        """
        Generate a STAR response template based on resume experience
        
        Args:
            resume: ResumeData object
            question: The interview question to answer
            experience_type: 'work' or 'project'
            
        Returns:
            Dict with STAR structure and suggested content
        """
        result = {
            'question': question,
            'star_structure': self.STAR_TEMPLATE,
            'suggested_content': {},
            'example_response': '',
            'tips': [],
        }
        
        # Find relevant experience
        if experience_type == 'work' and resume.work_experience:
            work = resume.work_experience[0]  # Use first work experience
            result['suggested_content'] = {
                'situation': f"At {work.company}, I was working as a {work.position}...",
                'task': f"My responsibility was to {work.description[:100] if work.description else 'deliver key projects'}...",
                'action': self._generate_action_suggestions(work),
                'result': self._generate_result_suggestions(work),
            }
            result['tips'] = [
                'Use specific numbers and percentages to quantify your results.',
                'Focus on YOUR actions, not team actions.',
                'Keep the story concise - aim for 2-3 minutes.',
            ]
        
        elif experience_type == 'project' and resume.projects:
            proj = resume.projects[0]
            result['suggested_content'] = {
                'situation': f"I was working on the project '{proj.name}' as a {proj.role}...",
                'task': f"The goal was to {proj.description[:100] if proj.description else 'deliver a functional solution'}...",
                'action': self._generate_project_action_suggestions(proj),
                'result': self._generate_project_result_suggestions(proj),
            }
        
        # Generate example response
        if result['suggested_content']:
            result['example_response'] = self._compose_star_response(
                result['suggested_content'], question
            )
        
        return result
    
    def _generate_action_suggestions(self, work) -> str:
        """Generate action suggestions from work experience"""
        actions = []
        if work.achievements:
            for ach in work.achievements[:2]:
                actions.append(f"- {ach}")
        if work.description:
            actions.append(f"- {work.description[:100]}")
        return '\n'.join(actions) if actions else "- Describe the specific steps you took"
    
    def _generate_result_suggestions(self, work) -> str:
        """Generate result suggestions from work achievements"""
        if work.achievements:
            results = []
            for ach in work.achievements:
                # Look for quantifiable results
                if any(char.isdigit() for char in ach):
                    results.append(ach)
            return '\n'.join(results[:2]) if results else "- Describe the positive outcome"
        return "- Describe the positive outcome and impact"
    
    def _generate_project_action_suggestions(self, proj) -> str:
        """Generate action suggestions from project experience"""
        actions = []
        if proj.technologies:
            actions.append(f"- Used {', '.join(proj.technologies)} to build the solution")
        if proj.achievements:
            for ach in proj.achievements[:2]:
                actions.append(f"- {ach}")
        return '\n'.join(actions) if actions else "- Describe your technical approach"
    
    def _generate_project_result_suggestions(self, proj) -> str:
        """Generate result suggestions from project achievements"""
        if proj.achievements:
            return '\n'.join(proj.achievements[:2])
        return "- Describe the project outcome and learnings"
    
    def _compose_star_response(self, content: Dict, question: str) -> str:
        """Compose a complete STAR response example"""
        parts = []
        
        if 'situation' in content:
            parts.append(f"[Situation] {content['situation']}")
        
        if 'task' in content:
            parts.append(f"[Task] {content['task']}")
        
        if 'action' in content:
            parts.append(f"[Action] {content['action']}")
        
        if 'result' in content:
            parts.append(f"[Result] {content['result']}")
        
        return '\n\n'.join(parts)
    
    def simulate_mock_interview(
        self, resume: ResumeData, target_position: str = '',
        num_questions: int = 5
    ) -> Dict[str, Any]:
        """
        Generate a mock interview session
        
        Args:
            resume: ResumeData object
            target_position: Target job position
            num_questions: Number of questions in the session
            
        Returns:
            Dict with interview session structure
        """
        questions_result = self.generate_interview_questions(
            resume, target_position, 
            ['behavioral', 'technical', 'situational'],
            count_per_type=2
        )
        
        # Select questions for the session
        all_questions = (
            questions_result['behavioral'] +
            questions_result['technical'] +
            questions_result['situational'] +
            questions_result['custom_based_on_resume']
        )
        
        selected = random.sample(all_questions, min(num_questions, len(all_questions)))
        
        session = {
            'session_id': random.randint(10000, 99999),
            'target_position': target_position or resume.title,
            'questions': selected,
            'total_questions': len(selected),
            'time_limit_minutes': len(selected) * 3,  # 3 minutes per question
            'evaluation_criteria': self._get_evaluation_criteria(),
            'tips': self._get_interview_tips(),
        }
        
        return session
    
    def _get_evaluation_criteria(self) -> List[Dict]:
        """Get criteria for evaluating interview responses"""
        return [
            {'criterion': 'Clarity', 'description': 'Is the answer clear and easy to understand?'},
            {'criterion': 'Structure', 'description': 'Does the answer follow a logical structure (like STAR)?'},
            {'criterion': 'Specificity', 'description': 'Does the answer include specific examples and details?'},
            {'criterion': 'Relevance', 'description': 'Is the answer relevant to the question asked?'},
            {'criterion': 'Quantification', 'description': 'Does the answer include measurable results?'},
        ]
    
    def evaluate_response(
        self, question: str, response: str, 
        question_type: str = 'behavioral'
    ) -> Dict[str, Any]:
        """
        Evaluate an interview response (mock implementation)
        
        Args:
            question: The interview question
            response: User's response
            question_type: Type of question
            
        Returns:
            Dict with evaluation scores and feedback
        """
        # Simple heuristic evaluation
        scores = {}
        feedback = []
        
        # Check for STAR structure indicators
        star_keywords = ['situation', 'task', 'action', 'result', '当时', '负责', '采取', '结果']
        star_count = sum(1 for kw in star_keywords if kw.lower() in response.lower())
        scores['structure'] = min(100, star_count * 25)
        
        # Check for quantification
        has_numbers = any(char.isdigit() for char in response)
        scores['quantification'] = 80 if has_numbers else 40
        
        # Check response length (should be substantial but not too long)
        word_count = len(response.split())
        if word_count < 50:
            scores['depth'] = 30
            feedback.append('Response is too brief. Provide more details.')
        elif word_count > 300:
            scores['depth'] = 70
            feedback.append('Response might be too long. Keep it concise.')
        else:
            scores['depth'] = 90
        
        # Check for action verbs
        action_verbs = ['led', 'managed', 'developed', 'implemented', 'created', 'improved',
                       '主导', '负责', '开发', '实现', '提升', '优化']
        has_action = any(verb in response.lower() for verb in action_verbs)
        scores['action_focus'] = 90 if has_action else 50
        
        # Overall score
        overall = sum(scores.values()) / len(scores)
        
        # Generate feedback
        if scores['structure'] < 50:
            feedback.append('Consider using the STAR method: Situation, Task, Action, Result.')
        if scores['quantification'] < 60:
            feedback.append('Add specific numbers or percentages to quantify your results.')
        if not has_action:
            feedback.append('Use strong action verbs to describe your contributions.')
        
        if overall >= 80:
            overall_feedback = 'Excellent response! Well-structured and detailed.'
        elif overall >= 60:
            overall_feedback = 'Good response with room for improvement.'
        else:
            overall_feedback = 'Response needs improvement. Review the suggestions below.'
        
        return {
            'question': question,
            'response': response,
            'scores': scores,
            'overall_score': round(overall, 1),
            'grade': 'A' if overall >= 80 else 'B' if overall >= 60 else 'C' if overall >= 40 else 'D',
            'feedback': feedback,
            'overall_feedback': overall_feedback,
        }


class PortfolioManager:
    """Portfolio/Project Attachment Manager"""
    
    ALLOWED_TYPES = {
        'image': ['jpg', 'jpeg', 'png', 'gif', 'webp'],
        'document': ['pdf', 'doc', 'docx'],
        'code': ['zip', 'tar', 'gz'],
        'link': ['url', 'github', 'demo'],
    }
    
    def suggest_portfolio_description(
        self, project_name: str, role: str, 
        technologies: List[str], achievements: List[str]
    ) -> Dict[str, Any]:
        """
        Generate AI-suggested portfolio description
        
        Args:
            project_name: Name of the project
            role: User's role in the project
            technologies: Technologies used
            achievements: Project achievements
            
        Returns:
            Dict with suggested descriptions
        """
        suggestions = {
            'short_description': '',
            'detailed_description': '',
            'highlight_points': [],
            'keywords': [],
        }
        
        # Generate short description
        tech_str = ', '.join(technologies[:3]) if technologies else 'various technologies'
        suggestions['short_description'] = (
            f"As {role} on {project_name}, I delivered a successful solution using {tech_str}."
        )
        
        # Generate detailed description
        if achievements:
            ach_str = '. '.join(achievements[:2])
            suggestions['detailed_description'] = (
                f"{project_name} was a key project where I served as {role}. "
                f"Key achievements: {ach_str}. "
                f"Technologies: {tech_str}."
            )
        else:
            suggestions['detailed_description'] = (
                f"{project_name} - A {role} project showcasing expertise in {tech_str}. "
                f"This project demonstrates my ability to deliver quality solutions."
            )
        
        # Generate highlight points
        highlights = []
        if technologies:
            highlights.append(f"Tech Stack: {tech_str}")
        if achievements:
            highlights.extend(achievements[:3])
        if role:
            highlights.append(f"Role: {role}")
        suggestions['highlight_points'] = highlights
        
        # Extract keywords
        keywords = []
        keywords.extend(technologies[:5])
        if role:
            keywords.append(role)
        suggestions['keywords'] = keywords
        
        return suggestions
    
    def validate_attachment(self, file_type: str, file_size: int) -> Dict[str, Any]:
        """
        Validate attachment file
        
        Args:
            file_type: File extension
            file_size: File size in bytes
            
        Returns:
            Dict with validation result
        """
        max_size = 10 * 1024 * 1024  # 10MB
        
        result = {
            'valid': True,
            'errors': [],
            'warnings': [],
        }
        
        # Check file type
        all_allowed = []
        for types in self.ALLOWED_TYPES.values():
            all_allowed.extend(types)
        
        if file_type.lower() not in all_allowed:
            result['valid'] = False
            result['errors'].append(f"File type '{file_type}' is not allowed.")
        
        # Check file size
        if file_size > max_size:
            result['valid'] = False
            result['errors'].append(f"File size exceeds limit of 10MB.")
        elif file_size > 5 * 1024 * 1024:
            result['warnings'].append("File size is large. Consider compressing.")
        
        return result