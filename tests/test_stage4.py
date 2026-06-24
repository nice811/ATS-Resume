import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from interview_prep import InterviewPreparer, PortfolioManager
from models import ResumeData


class TestInterviewPreparer:
    def __init__(self):
        self.preparer = InterviewPreparer()
        self._get_sample_resume()
    
    def _get_sample_resume(self):
        self.resume = ResumeData.from_dict({
            'name': 'Test User',
            'title': 'Senior Frontend Engineer',
            'summary': '5 years experience in frontend development',
            'contact': {'email': 'test@test.com', 'phone': '123456'},
            'work_experience': [
                {
                    'id': 'w1',
                    'company': 'Tech Corp',
                    'position': 'Senior Frontend Engineer',
                    'start_date': '2022-01',
                    'end_date': '',
                    'current': True,
                    'description': 'Leading frontend development',
                    'achievements': [
                        'Improved page load speed by 60%',
                        'Led team of 5 developers'
                    ]
                }
            ],
            'education': [{'id': 'e1', 'school': 'University', 'major': 'CS', 'degree': 'Bachelor'}],
            'projects': [
                {
                    'id': 'p1',
                    'name': 'Admin System',
                    'role': 'Frontend Lead',
                    'description': 'Enterprise admin platform',
                    'achievements': ['Built with React 18'],
                    'technologies': ['React', 'TypeScript', 'Redux']
                }
            ],
            'skills': [{'category': 'Frontend', 'items': ['React', 'Vue', 'TypeScript']}],
            'awards': [],
            'languages': []
        })
    
    def test_generate_interview_questions(self):
        result = self.preparer.generate_interview_questions(
            self.resume, 'Senior Frontend Engineer',
            ['behavioral', 'technical', 'situational'], 2
        )
        assert 'behavioral' in result
        assert 'technical' in result
        assert 'situational' in result
        assert 'tips' in result
        assert len(result['behavioral']) > 0
        assert len(result['technical']) > 0
        assert len(result['situational']) > 0
        print(f'✅ test_generate_interview_questions passed')
    
    def test_detect_job_category(self):
        cat = self.preparer._detect_job_category('前端开发工程师')
        assert cat == 'frontend'
        
        cat = self.preparer._detect_job_category('backend developer')
        assert cat == 'backend'
        
        cat = self.preparer._detect_job_category('产品经理')
        assert cat == 'product'
        
        cat = self.preparer._detect_job_category('unknown position')
        assert cat is None
        print('✅ test_detect_job_category passed')
    
    def test_generate_resume_specific_questions(self):
        questions = self.preparer._generate_resume_specific_questions(self.resume)
        assert len(questions) > 0
        assert any('Tech Corp' in q['question'] for q in questions)
        print(f'✅ test_generate_resume_specific_questions passed ({len(questions)} questions)')
    
    def test_generate_star_response(self):
        result = self.preparer.generate_star_response(
            self.resume, 'Tell me about a challenging project', 'work'
        )
        assert 'question' in result
        assert 'star_structure' in result
        assert 'suggested_content' in result
        assert 'situation' in result['suggested_content']
        assert 'task' in result['suggested_content']
        assert 'action' in result['suggested_content']
        assert 'result' in result['suggested_content']
        print('✅ test_generate_star_response passed')
    
    def test_simulate_mock_interview(self):
        session = self.preparer.simulate_mock_interview(self.resume, 'Senior Frontend Engineer', 5)
        assert 'session_id' in session
        assert 'questions' in session
        assert 'total_questions' in session
        assert 'time_limit_minutes' in session
        assert 'evaluation_criteria' in session
        assert len(session['questions']) > 0
        print(f'✅ test_simulate_mock_interview passed (session #{session["session_id"]})')
    
    def test_evaluate_response(self):
        good_response = '''
        At Tech Corp, I was working as a Senior Frontend Engineer. 
        My responsibility was to improve the website performance. 
        I led the team to refactor the frontend architecture, implementing lazy loading and code splitting. 
        As a result, we improved page load speed by 60% and reduced bounce rate by 20%.
        '''
        
        result = self.preparer.evaluate_response(
            'Tell me about a challenging project', good_response, 'behavioral'
        )
        assert 'scores' in result
        assert 'overall_score' in result
        assert 'grade' in result
        assert 'feedback' in result
        assert result['overall_score'] > 50
        print(f'✅ test_evaluate_response passed (score: {result["overall_score"]}, grade: {result["grade"]})')
    
    def test_evaluate_short_response(self):
        short_response = 'I worked on a project.'
        result = self.preparer.evaluate_response(
            'Tell me about a challenging project', short_response, 'behavioral'
        )
        assert result['scores']['depth'] < 50
        assert len(result['feedback']) > 0
        print(f'✅ test_evaluate_short_response passed (correctly identified as brief)')
    
    def test_get_interview_tips(self):
        tips = self.preparer._get_interview_tips()
        assert len(tips) > 0
        assert all(isinstance(t, str) for t in tips)
        print(f'✅ test_get_interview_tips passed ({len(tips)} tips)')
    
    def run_all(self):
        print('\n=== Testing InterviewPreparer ===')
        self.test_generate_interview_questions()
        self.test_detect_job_category()
        self.test_generate_resume_specific_questions()
        self.test_generate_star_response()
        self.test_simulate_mock_interview()
        self.test_evaluate_response()
        self.test_evaluate_short_response()
        self.test_get_interview_tips()
        print('✅ All InterviewPreparer tests passed')


class TestPortfolioManager:
    def __init__(self):
        self.manager = PortfolioManager()
    
    def test_suggest_portfolio_description(self):
        result = self.manager.suggest_portfolio_description(
            project_name='Admin Dashboard',
            role='Frontend Lead',
            technologies=['React', 'TypeScript', 'Redux'],
            achievements=['Improved UX by 40%', 'Delivered on time']
        )
        assert 'short_description' in result
        assert 'detailed_description' in result
        assert 'highlight_points' in result
        assert 'keywords' in result
        assert 'React' in result['keywords']
        print('✅ test_suggest_portfolio_description passed')
    
    def test_validate_attachment_valid(self):
        result = self.manager.validate_attachment('jpg', 1024 * 1024)
        assert result['valid'] is True
        assert len(result['errors']) == 0
        print('✅ test_validate_attachment_valid passed')
    
    def test_validate_attachment_invalid_type(self):
        result = self.manager.validate_attachment('exe', 1024)
        assert result['valid'] is False
        assert len(result['errors']) > 0
        print('✅ test_validate_attachment_invalid_type passed')
    
    def test_validate_attachment_large_size(self):
        result = self.manager.validate_attachment('pdf', 20 * 1024 * 1024)
        assert result['valid'] is False
        assert any('size' in e.lower() for e in result['errors'])
        print('✅ test_validate_attachment_large_size passed')
    
    def test_validate_attachment_warning(self):
        result = self.manager.validate_attachment('pdf', 8 * 1024 * 1024)
        assert result['valid'] is True
        assert len(result['warnings']) > 0
        print('✅ test_validate_attachment_warning passed')
    
    def run_all(self):
        print('\n=== Testing PortfolioManager ===')
        self.test_suggest_portfolio_description()
        self.test_validate_attachment_valid()
        self.test_validate_attachment_invalid_type()
        self.test_validate_attachment_large_size()
        self.test_validate_attachment_warning()
        print('✅ All PortfolioManager tests passed')


def main():
    print('=' * 60)
    print('Stage 4 - Comprehensive Test Suite')
    print('=' * 60)
    
    try:
        interview_tests = TestInterviewPreparer()
        interview_tests.run_all()
    except Exception as e:
        print(f'❌ InterviewPreparer tests failed: {e}')
        import traceback
        traceback.print_exc()
    
    try:
        portfolio_tests = TestPortfolioManager()
        portfolio_tests.run_all()
    except Exception as e:
        print(f'❌ PortfolioManager tests failed: {e}')
        import traceback
        traceback.print_exc()
    
    print('\n' + '=' * 60)
    print('All Stage 4 Tests Completed!')
    print('=' * 60)


if __name__ == '__main__':
    main()