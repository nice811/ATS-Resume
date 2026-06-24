import sys
import os
import json
import tempfile
import shutil

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from version_manager import VersionManager, ShareManager
from resume_analyzer import ResumeAnalyzer, JobSuggestionEngine
from models import ResumeData


class TestVersionManager:
    def __init__(self):
        self.test_dir = tempfile.mkdtemp()
        self.original_data_dir = os.path.join(os.path.dirname(__file__), '..', 'backend', 'data')
        os.environ['VERSION_TEST_DIR'] = self.test_dir
        
        from version_manager import VERSIONS_DIR, SHARE_DIR
        self._orig_versions_dir = VERSIONS_DIR
        self._orig_share_dir = SHARE_DIR
        
        import version_manager
        version_manager.VERSIONS_DIR = os.path.join(self.test_dir, 'versions')
        version_manager.SHARE_DIR = os.path.join(self.test_dir, 'shares')
        os.makedirs(version_manager.VERSIONS_DIR, exist_ok=True)
        os.makedirs(version_manager.SHARE_DIR, exist_ok=True)
        
        self.vm = VersionManager()
        self.sm = ShareManager()
        self.resume_id = 'test_resume_001'
    
    def cleanup(self):
        shutil.rmtree(self.test_dir, ignore_errors=True)
    
    def test_create_version(self):
        resume_data = {
            'name': 'Test User',
            'title': 'Test Position',
            'summary': 'Test summary'
        }
        version = self.vm.create_version(self.resume_id, resume_data, 'v1', 'First version')
        assert version is not None
        assert 'version_id' in version
        assert version['name'] == 'v1'
        assert version['description'] == 'First version'
        print('✅ test_create_version passed')
        return version['version_id']
    
    def test_list_versions(self):
        self.vm.create_version(self.resume_id, {'name': 'Test'}, 'v1')
        self.vm.create_version(self.resume_id, {'name': 'Test2'}, 'v2')
        versions = self.vm.list_versions(self.resume_id)
        assert len(versions) >= 2
        print('✅ test_list_versions passed')
    
    def test_get_version(self):
        vid = self.test_create_version()
        version = self.vm.get_version(self.resume_id, vid)
        assert version is not None
        assert version['data']['name'] == 'Test User'
        print('✅ test_get_version passed')
    
    def test_restore_version(self):
        self.vm.create_version(self.resume_id, {'name': 'Old'}, 'old')
        vid2 = self.vm.create_version(self.resume_id, {'name': 'New'}, 'new')['version_id']
        restored = self.vm.restore_version(self.resume_id, vid2)
        assert restored is not None
        assert restored['name'] == 'New'
        print('✅ test_restore_version passed')
    
    def test_delete_version(self):
        vid = self.test_create_version()
        result = self.vm.delete_version(self.resume_id, vid)
        assert result is True
        version = self.vm.get_version(self.resume_id, vid)
        assert version is None
        print('✅ test_delete_version passed')
    
    def test_diff_versions(self):
        v1 = self.vm.create_version(self.resume_id, {'name': 'A', 'title': 'T1'}, 'v1')['version_id']
        v2 = self.vm.create_version(self.resume_id, {'name': 'A', 'title': 'T2', 'summary': 's'}, 'v2')['version_id']
        diff = self.vm.diff_versions(self.resume_id, v1, v2)
        assert 'added' in diff
        assert 'changed' in diff
        print('✅ test_diff_versions passed')
    
    def run_all(self):
        print('\n=== Testing VersionManager ===')
        self.test_create_version()
        self.test_list_versions()
        self.test_get_version()
        self.test_restore_version()
        self.test_delete_version()
        self.test_diff_versions()
        print('✅ All VersionManager tests passed')


class TestShareManager:
    def __init__(self):
        self.test_dir = tempfile.mkdtemp()
        
        import version_manager
        self._orig_share_dir = version_manager.SHARE_DIR
        version_manager.SHARE_DIR = os.path.join(self.test_dir, 'shares')
        os.makedirs(version_manager.SHARE_DIR, exist_ok=True)
        
        self.sm = ShareManager()
        self.resume_id = 'test_resume_001'
        self.resume_data = {
            'name': 'Share Test User',
            'title': 'Test Engineer',
            'summary': 'Test summary for sharing'
        }
    
    def cleanup(self):
        shutil.rmtree(self.test_dir, ignore_errors=True)
    
    def test_create_share(self):
        share = self.sm.create_share(
            self.resume_id, self.resume_data,
            template='classic', title='Test Share', expire_days=30
        )
        assert share is not None
        assert 'share_token' in share
        assert share['title'] == 'Test Share'
        assert share['template'] == 'classic'
        assert share['view_count'] == 0
        print('✅ test_create_share passed')
        return share['share_token']
    
    def test_get_share(self):
        token = self.test_create_share()
        share = self.sm.get_share(token)
        assert share is not None
        assert share['data']['name'] == 'Share Test User'
        assert share['meta']['view_count'] == 1
        print('✅ test_get_share passed')
    
    def test_list_shares(self):
        self.sm.create_share(self.resume_id, self.resume_data, title='Share 1')
        self.sm.create_share(self.resume_id, self.resume_data, title='Share 2')
        shares = self.sm.list_shares(self.resume_id)
        assert len(shares) >= 2
        print('✅ test_list_shares passed')
    
    def test_update_share(self):
        token = self.test_create_share()
        updated = self.sm.update_share(token, enabled=False, title='Updated')
        assert updated is not None
        assert updated['title'] == 'Updated'
        assert updated['enabled'] is False
        print('✅ test_update_share passed')
    
    def test_delete_share(self):
        token = self.test_create_share()
        result = self.sm.delete_share(token)
        assert result is True
        share = self.sm.get_share(token)
        assert share is None
        print('✅ test_delete_share passed')
    
    def run_all(self):
        print('\n=== Testing ShareManager ===')
        self.test_create_share()
        self.test_get_share()
        self.test_list_shares()
        self.test_update_share()
        self.test_delete_share()
        print('✅ All ShareManager tests passed')


class TestResumeAnalyzer:
    def __init__(self):
        self.analyzer = ResumeAnalyzer()
    
    def _get_sample_resume(self):
        return ResumeData.from_dict({
            'name': 'Test User',
            'title': 'Senior Frontend Engineer',
            'summary': '5 years of experience in frontend development with React, Vue, TypeScript. Proven track record of building large-scale applications.',
            'contact': {
                'email': 'test@example.com',
                'phone': '123-456-7890',
                'linkedin': 'linkedin.com/in/test',
                'github': 'github.com/test'
            },
            'work_experience': [
                {
                    'id': 'w1',
                    'company': 'Tech Corp',
                    'position': 'Senior Frontend Engineer',
                    'start_date': '2022-01',
                    'end_date': '',
                    'current': True,
                    'description': 'Leading frontend architecture and development',
                    'achievements': [
                        'Led website redesign, improving page load speed by 60%',
                        'Built monitoring system, increasing issue detection efficiency by 80%',
                        'Managed team of 5 engineers delivering multiple projects'
                    ]
                },
                {
                    'id': 'w2',
                    'company': 'Startup Inc',
                    'position': 'Frontend Developer',
                    'start_date': '2019-07',
                    'end_date': '2021-12',
                    'current': False,
                    'description': 'Developed e-commerce platform',
                    'achievements': [
                        'Developed product page with 100K+ daily visits',
                        'Optimized first contentful paint from 3.5s to 1.2s'
                    ]
                }
            ],
            'education': [
                {
                    'id': 'e1',
                    'school': 'Test University',
                    'major': 'Computer Science',
                    'degree': 'Bachelor',
                    'start_date': '2015-09',
                    'end_date': '2019-06'
                }
            ],
            'projects': [
                {
                    'id': 'p1',
                    'name': 'Admin System',
                    'role': 'Frontend Lead',
                    'start_date': '2023-01',
                    'end_date': '2023-06',
                    'description': 'Enterprise admin management platform',
                    'achievements': [
                        'Built architecture with React 18 + TypeScript',
                        'Delivered on time with 95% customer satisfaction'
                    ],
                    'technologies': ['React', 'TypeScript', 'Ant Design', 'Redux']
                }
            ],
            'skills': [
                {
                    'category': 'Frontend Frameworks',
                    'items': ['React', 'Vue', 'Next.js', 'Nuxt.js']
                },
                {
                    'category': 'Languages',
                    'items': ['JavaScript', 'TypeScript', 'Python']
                },
                {
                    'category': 'Tools',
                    'items': ['Webpack', 'Vite', 'Jest', 'ESLint']
                }
            ],
            'awards': [],
            'languages': []
        })
    
    def test_calculate_ats_score(self):
        resume = self._get_sample_resume()
        result = self.analyzer.calculate_ats_score(resume)
        assert 'total_score' in result
        assert 'grade' in result
        assert 'breakdown' in result
        assert result['total_score'] > 0
        assert result['total_score'] <= 100
        assert result['grade'] in ['A', 'B', 'C', 'D']
        print(f'✅ test_calculate_ats_score passed (score: {result["total_score"]}, grade: {result["grade"]})')
    
    def test_analyze_content(self):
        resume = self._get_sample_resume()
        result = self.analyzer.analyze_content(resume)
        assert 'total_characters' in result
        assert 'total_words' in result
        assert 'completeness_percentage' in result
        assert result['total_words'] > 0
        assert result['completeness_percentage'] > 0
        print('✅ test_analyze_content passed')
    
    def test_analyze_skills(self):
        resume = self._get_sample_resume()
        result = self.analyzer.analyze_skills(resume)
        assert 'total_skills' in result
        assert 'category_distribution' in result
        assert result['total_skills'] > 0
        assert len(result['category_distribution']) > 0
        print('✅ test_analyze_skills passed')
    
    def test_analyze_achievements(self):
        resume = self._get_sample_resume()
        result = self.analyzer.analyze_achievements(resume)
        assert 'total_achievements' in result
        assert 'quantified_ratio' in result
        assert result['total_achievements'] > 0
        print('✅ test_analyze_achievements passed')
    
    def test_generate_suggestions(self):
        resume = self._get_sample_resume()
        suggestions = self.analyzer.generate_suggestions(resume)
        assert isinstance(suggestions, list)
        print(f'✅ test_generate_suggestions passed ({len(suggestions)} suggestions)')
    
    def test_jd_match(self):
        resume = self._get_sample_resume()
        jd = 'We are looking for a frontend engineer with React, TypeScript, and Node.js experience'
        result = self.analyzer.calculate_ats_score(resume, jd)
        assert 'breakdown' in result
        print('✅ test_jd_match passed')
    
    def test_full_analysis(self):
        resume = self._get_sample_resume()
        result = self.analyzer.analyze(resume)
        assert 'ats_score' in result
        assert 'content_analysis' in result
        assert 'skill_analysis' in result
        assert 'achievement_analysis' in result
        assert 'suggestions' in result
        print('✅ test_full_analysis passed')
    
    def run_all(self):
        print('\n=== Testing ResumeAnalyzer ===')
        self.test_calculate_ats_score()
        self.test_analyze_content()
        self.test_analyze_skills()
        self.test_analyze_achievements()
        self.test_generate_suggestions()
        self.test_jd_match()
        self.test_full_analysis()
        print('✅ All ResumeAnalyzer tests passed')


class TestJobSuggestionEngine:
    def __init__(self):
        self.engine = JobSuggestionEngine()
    
    def test_suggest_positions(self):
        positions = self.engine.suggest_positions('前端')
        assert len(positions) > 0
        print(f'✅ test_suggest_positions passed ({len(positions)} results)')
    
    def test_match_job(self):
        job = self.engine.match_job('前端开发工程师')
        assert job is not None
        assert 'name' in job
        assert 'common_responsibilities' in job
        assert 'common_achievements' in job
        assert 'key_skills' in job
        print(f'✅ test_match_job passed (found: {job["name"]})')
    
    def test_match_job_alias(self):
        job = self.engine.match_job('frontend')
        assert job is not None
        print(f'✅ test_match_job_alias passed (found: {job["name"]})')
    
    def test_get_responsibilities(self):
        resp = self.engine.get_responsibilities('前端开发工程师')
        assert len(resp) > 0
        print(f'✅ test_get_responsibilities passed ({len(resp)} items)')
    
    def test_get_achievements_template(self):
        ach = self.engine.get_achievements_template('产品经理')
        assert len(ach) > 0
        print(f'✅ test_get_achievements_template passed ({len(ach)} items)')
    
    def test_get_key_skills(self):
        skills = self.engine.get_key_skills('后端开发工程师')
        assert len(skills) > 0
        print(f'✅ test_get_key_skills passed ({len(skills)} skills)')
    
    def test_unknown_position(self):
        job = self.engine.match_job('unknown_position_xyz')
        assert job is None
        print('✅ test_unknown_position passed')
    
    def run_all(self):
        print('\n=== Testing JobSuggestionEngine ===')
        self.test_suggest_positions()
        self.test_match_job()
        self.test_match_job_alias()
        self.test_get_responsibilities()
        self.test_get_achievements_template()
        self.test_get_key_skills()
        self.test_unknown_position()
        print('✅ All JobSuggestionEngine tests passed')


def main():
    print('=' * 60)
    print('Stage 3 - Comprehensive Test Suite')
    print('=' * 60)
    
    try:
        version_tests = TestVersionManager()
        version_tests.run_all()
        version_tests.cleanup()
    except Exception as e:
        print(f'❌ VersionManager tests failed: {e}')
        import traceback
        traceback.print_exc()
    
    try:
        share_tests = TestShareManager()
        share_tests.run_all()
        share_tests.cleanup()
    except Exception as e:
        print(f'❌ ShareManager tests failed: {e}')
        import traceback
        traceback.print_exc()
    
    try:
        analyzer_tests = TestResumeAnalyzer()
        analyzer_tests.run_all()
    except Exception as e:
        print(f'❌ ResumeAnalyzer tests failed: {e}')
        import traceback
        traceback.print_exc()
    
    try:
        job_tests = TestJobSuggestionEngine()
        job_tests.run_all()
    except Exception as e:
        print(f'❌ JobSuggestionEngine tests failed: {e}')
        import traceback
        traceback.print_exc()
    
    print('\n' + '=' * 60)
    print('All Stage 3 Tests Completed!')
    print('=' * 60)


if __name__ == '__main__':
    main()
