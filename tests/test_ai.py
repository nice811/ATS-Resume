import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

import unittest
from ai_module import MockAIBackend, AIService, get_ai_service
from ai_features import ContentPolisher, SummaryGenerator, SkillMatcher
from models import ResumeData, Contact, WorkExperience, Education, Project, Skill


class TestMockAIBackend(unittest.TestCase):
    def setUp(self):
        self.backend = MockAIBackend()
    
    def test_polish_responds(self):
        messages = [{"role": "user", "content": "请润色这段描述"}]
        result = self.backend.chat(messages)
        self.assertTrue(len(result) > 0)
        self.assertIn("项目", result)
    
    def test_summary_responds(self):
        messages = [{"role": "user", "content": "生成个人简介"}]
        result = self.backend.chat(messages)
        self.assertTrue(len(result) > 50)
    
    def test_skills_responds_json(self):
        import json
        messages = [{"role": "user", "content": "分析技能匹配"}]
        result = self.backend.chat(messages)
        data = json.loads(result)
        self.assertIn("matched_keywords", data)
        self.assertIn("missing_keywords", data)
        self.assertIn("suggestions", data)
    
    def test_questions_responds_list(self):
        import json
        messages = [{"role": "user", "content": "请提问引导"}]
        result = self.backend.chat(messages)
        questions = json.loads(result)
        self.assertIsInstance(questions, list)
        self.assertTrue(len(questions) > 0)


class TestAIService(unittest.TestCase):
    def test_get_service_returns_service(self):
        service = get_ai_service()
        self.assertIsInstance(service, AIService)
    
    def test_set_backend(self):
        service = AIService()
        backend = MockAIBackend()
        service.set_backend(backend)
        self.assertEqual(service.backend, backend)
    
    def test_chat_delegates_to_backend(self):
        service = AIService(MockAIBackend())
        result = service.chat([{"role": "user", "content": "润色一下"}])
        self.assertTrue(len(result) > 0)


class TestContentPolisher(unittest.TestCase):
    def setUp(self):
        self.polisher = ContentPolisher()
    
    def test_polish_description(self):
        result = self.polisher.polish_description("负责项目管理")
        self.assertTrue(len(result) > 0)
        self.assertNotEqual(result, "负责项目管理")
    
    def test_polish_empty_description(self):
        result = self.polisher.polish_description("")
        self.assertEqual(result, "")
    
    def test_polish_none_description(self):
        result = self.polisher.polish_description(None)
        self.assertEqual(result, "")
    
    def test_polish_achievements(self):
        achievements = ["完成了项目", "做了一些工作"]
        result = self.polisher.polish_achievements(achievements)
        self.assertTrue(len(result) > 0)
    
    def test_polish_empty_achievements(self):
        result = self.polisher.polish_achievements([])
        self.assertEqual(result, [])
    
    def test_generate_questions(self):
        questions = self.polisher.generate_questions("负责项目管理")
        self.assertTrue(len(questions) > 0)
        self.assertIsInstance(questions, list)
    
    def test_generate_questions_empty(self):
        questions = self.polisher.generate_questions("")
        self.assertEqual(questions, [])
    
    def test_inject_keywords(self):
        result = self.polisher.inject_keywords("负责开发", ["Python", "Flask"])
        self.assertTrue(len(result) > 0)
    
    def test_inject_keywords_empty_desc(self):
        result = self.polisher.inject_keywords("", ["Python"])
        self.assertEqual(result, "")
    
    def test_inject_keywords_empty_keywords(self):
        result = self.polisher.inject_keywords("hello", [])
        self.assertEqual(result, "hello")


class TestSummaryGenerator(unittest.TestCase):
    def setUp(self):
        self.generator = SummaryGenerator()
        self.resume = ResumeData(
            name="测试用户",
            title="测试工程师",
            summary="原简介",
            contact=Contact(email="test@test.com"),
            work_experience=[
                WorkExperience(
                    company="测试公司",
                    position="高级工程师",
                    start_date="2020-01",
                    end_date="2023-01",
                    description="负责后端开发",
                    achievements=["完成重要项目"]
                )
            ],
            education=[
                Education(school="测试大学", major="计算机", degree="本科")
            ],
            projects=[
                Project(name="测试项目", role="负责人", achievements=["项目成功"])
            ],
            skills=[
                Skill(category="编程语言", items=["Python", "Java"]),
                Skill(category="框架", items=["Flask", "Spring"])
            ]
        )
    
    def test_generate_summary(self):
        result = self.generator.generate(self.resume, "高级工程师")
        self.assertTrue(len(result) > 50)
    
    def test_generate_without_position(self):
        result = self.generator.generate(self.resume)
        self.assertTrue(len(result) > 0)
    
    def test_generate_empty_resume(self):
        empty_resume = ResumeData()
        result = self.generator.generate(empty_resume)
        self.assertTrue(len(result) > 0)
    
    def test_extract_info(self):
        info = self.generator._extract_info(self.resume)
        self.assertIn("work_summary", info)
        self.assertIn("edu_summary", info)
        self.assertIn("skills_summary", info)
        self.assertIn("project_summary", info)
        self.assertIn("测试公司", info["work_summary"])
        self.assertIn("测试大学", info["edu_summary"])
        self.assertIn("Python", info["skills_summary"])


class TestSkillMatcher(unittest.TestCase):
    def setUp(self):
        self.matcher = SkillMatcher()
        self.jd = """
        职位要求：
        1. 精通React、Vue等前端框架
        2. 熟练掌握JavaScript、TypeScript
        3. 熟悉Node.js后端开发
        4. 了解Webpack、Vite等构建工具
        5. 有性能优化经验优先
        """
        self.user_skills = ["React", "JavaScript", "TypeScript", "CSS", "HTML"]
    
    def test_analyze_returns_dict(self):
        result = self.matcher.analyze(self.jd, self.user_skills)
        self.assertIsInstance(result, dict)
        self.assertIn("matched_keywords", result)
        self.assertIn("missing_keywords", result)
        self.assertIn("suggestions", result)
        self.assertIn("match_score", result)
    
    def test_analyze_match_score(self):
        result = self.matcher.analyze(self.jd, self.user_skills)
        self.assertIsInstance(result["match_score"], int)
        self.assertGreaterEqual(result["match_score"], 0)
        self.assertLessEqual(result["match_score"], 100)
    
    def test_analyze_suggestions(self):
        result = self.matcher.analyze(self.jd, self.user_skills)
        self.assertIsInstance(result["suggestions"], list)
        self.assertTrue(len(result["suggestions"]) > 0)
    
    def test_analyze_empty_jd(self):
        result = self.matcher.analyze("", self.user_skills)
        self.assertEqual(result["match_score"], 0)
        self.assertEqual(result["matched_keywords"], [])
    
    def test_analyze_empty_skills(self):
        result = self.matcher.analyze(self.jd, [])
        self.assertIsInstance(result, dict)
    
    def test_extract_skills_from_resume(self):
        resume = ResumeData(
            skills=[
                Skill(category="前端", items=["React", "Vue"]),
                Skill(category="后端", items=["Python"])
            ],
            projects=[
                Project(technologies=["Flask", "MySQL"])
            ],
            work_experience=[
                WorkExperience(description="使用Python和Redis进行开发")
            ]
        )
        skills = self.matcher.extract_all_skills_from_resume(resume)
        self.assertIn("React", skills)
        self.assertIn("Python", skills)
        self.assertIn("Flask", skills)


if __name__ == "__main__":
    unittest.main(verbosity=2)
