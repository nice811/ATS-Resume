import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

import unittest
from models import ResumeData, Contact, Education, WorkExperience, Project, Skill, Award, Language
from template_engine import TemplateEngine
from exporter import Exporter


class TestModels(unittest.TestCase):
    def test_resume_data_creation(self):
        resume = ResumeData(
            name="张三",
            title="软件工程师",
            summary="测试简介",
            contact=Contact(email="test@test.com", phone="13800000000")
        )
        self.assertEqual(resume.name, "张三")
        self.assertEqual(resume.title, "软件工程师")
        self.assertEqual(resume.contact.email, "test@test.com")

    def test_resume_data_to_dict(self):
        resume = ResumeData(
            name="张三",
            contact=Contact(email="test@test.com"),
            work_experience=[
                WorkExperience(company="测试公司", position="工程师", achievements=["成就1", "成就2"])
            ]
        )
        d = resume.to_dict()
        self.assertEqual(d["name"], "张三")
        self.assertEqual(d["contact"]["email"], "test@test.com")
        self.assertEqual(len(d["work_experience"]), 1)
        self.assertEqual(d["work_experience"][0]["company"], "测试公司")
        self.assertEqual(len(d["work_experience"][0]["achievements"]), 2)

    def test_resume_data_from_dict(self):
        data = {
            "name": "李四",
            "title": "前端工程师",
            "contact": {"email": "lisi@test.com", "phone": "13900000000"},
            "education": [
                {"id": "e1", "school": "清华大学", "major": "计算机", "degree": "本科"}
            ],
            "skills": [
                {"category": "前端", "items": ["React", "Vue"]}
            ]
        }
        resume = ResumeData.from_dict(data)
        self.assertEqual(resume.name, "李四")
        self.assertEqual(resume.contact.email, "lisi@test.com")
        self.assertEqual(len(resume.education), 1)
        self.assertEqual(resume.education[0].school, "清华大学")
        self.assertEqual(len(resume.skills), 1)
        self.assertEqual(resume.skills[0].items, ["React", "Vue"])

    def test_roundtrip(self):
        original = ResumeData(
            name="王五",
            title="后端工程师",
            contact=Contact(email="wang@test.com", github="github.com/wang"),
            work_experience=[
                WorkExperience(
                    id="w1",
                    company="A公司",
                    position="高级工程师",
                    start_date="2020-01",
                    end_date="2022-01",
                    current=False,
                    description="负责后端开发",
                    achievements=["完成系统重构", "性能提升50%"]
                )
            ],
            projects=[
                Project(
                    id="p1",
                    name="项目X",
                    role="负责人",
                    technologies=["Python", "Django"]
                )
            ],
            skills=[
                Skill(category="后端", items=["Python", "Go"]),
                Skill(category="数据库", items=["MySQL", "Redis"])
            ],
            awards=[Award(id="a1", name="优秀员工", issuer="公司", date="2023")],
            languages=[Language(name="英语", level="流利")]
        )
        d = original.to_dict()
        restored = ResumeData.from_dict(d)
        self.assertEqual(restored.name, original.name)
        self.assertEqual(len(restored.work_experience), 1)
        self.assertEqual(restored.work_experience[0].company, "A公司")
        self.assertEqual(len(restored.work_experience[0].achievements), 2)
        self.assertEqual(len(restored.skills), 2)
        self.assertEqual(restored.skills[1].items, ["MySQL", "Redis"])


class TestTemplateEngine(unittest.TestCase):
    def setUp(self):
        self.engine = TemplateEngine()
        self.resume = ResumeData(
            name="测试用户",
            title="测试职位",
            summary="测试个人简介",
            contact=Contact(
                email="test@example.com",
                phone="138-0000-0000",
                linkedin="linkedin.com/test",
                github="github.com/test"
            ),
            work_experience=[
                WorkExperience(
                    company="测试公司",
                    position="测试工程师",
                    start_date="2020-01",
                    end_date="2023-01",
                    current=False,
                    description="负责测试工作",
                    achievements=["提高测试覆盖率", "优化测试流程"]
                )
            ],
            education=[
                Education(
                    school="测试大学",
                    major="测试专业",
                    degree="本科",
                    start_date="2016-09",
                    end_date="2020-06",
                    gpa="3.5/4.0"
                )
            ],
            projects=[
                Project(
                    name="测试项目",
                    role="开发者",
                    start_date="2021-01",
                    end_date="2021-06",
                    description="一个测试项目",
                    achievements=["完成核心功能"],
                    technologies=["Python", "Flask"]
                )
            ],
            skills=[
                Skill(category="编程语言", items=["Python", "JavaScript"]),
                Skill(category="框架", items=["Flask", "React"])
            ],
            awards=[Award(name="测试奖项", issuer="测试机构", date="2022")],
            languages=[Language(name="中文", level="母语"), Language(name="英语", level="流利")]
        )

    def test_template_list(self):
        templates = self.engine.get_template_list()
        self.assertEqual(len(templates), 5)
        template_ids = [t["id"] for t in templates]
        self.assertIn("classic", template_ids)
        self.assertIn("modern", template_ids)
        self.assertIn("simple", template_ids)
        self.assertIn("professional", template_ids)
        self.assertIn("minimalist", template_ids)

    def test_classic_template_renders(self):
        html = self.engine.render(self.resume, "classic")
        self.assertIn("测试用户", html)
        self.assertIn("测试职位", html)
        self.assertIn("test@example.com", html)
        self.assertIn("测试公司", html)
        self.assertIn("测试大学", html)
        self.assertIn("工作经历", html)
        self.assertIn("教育背景", html)

    def test_modern_template_renders(self):
        html = self.engine.render(self.resume, "modern")
        self.assertIn("测试用户", html)
        self.assertIn("667eea", html)
        self.assertIn("测试公司", html)

    def test_simple_template_renders(self):
        html = self.engine.render(self.resume, "simple")
        self.assertIn("测试用户", html)
        self.assertIn("工作经历", html)

    def test_professional_template_renders(self):
        html = self.engine.render(self.resume, "professional")
        self.assertIn("测试用户", html)
        self.assertIn("职业概述", html)

    def test_minimalist_template_renders(self):
        html = self.engine.render(self.resume, "minimalist")
        self.assertIn("测试用户", html)
        self.assertIn("Experience", html)

    def test_invalid_template_falls_back_to_classic(self):
        html = self.engine.render(self.resume, "nonexistent")
        self.assertIn("测试用户", html)

    def test_empty_resume_renders(self):
        empty = ResumeData()
        html = self.engine.render(empty, "classic")
        self.assertIn("<!DOCTYPE html>", html)

    def test_html_escaping(self):
        resume = ResumeData(
            name="<script>alert('xss')</script>",
            contact=Contact(email="<b>test</b>@test.com")
        )
        html = self.engine.render(resume, "classic")
        self.assertNotIn("<script>", html)
        self.assertIn("&lt;script&gt;", html)


class TestExporter(unittest.TestCase):
    def setUp(self):
        self.engine = TemplateEngine()
        self.exporter = Exporter(self.engine)
        self.resume = ResumeData(
            name="测试用户",
            title="测试职位",
            summary="这是一段测试简介",
            contact=Contact(
                email="test@example.com",
                phone="138-0000-0000",
                github="github.com/test"
            ),
            work_experience=[
                WorkExperience(
                    company="测试公司",
                    position="工程师",
                    start_date="2020-01",
                    end_date="2023-01",
                    achievements=["成就1", "成就2"]
                )
            ],
            education=[
                Education(
                    school="测试大学",
                    major="计算机",
                    degree="本科",
                    start_date="2016-09",
                    end_date="2020-06"
                )
            ],
            skills=[
                Skill(category="编程语言", items=["Python", "Java"])
            ],
            languages=[Language(name="中文", level="母语")]
        )

    def test_export_txt(self):
        txt = self.exporter.export_txt(self.resume)
        self.assertIn("测试用户", txt)
        self.assertIn("测试职位", txt)
        self.assertIn("邮箱: test@example.com", txt)
        self.assertIn("工作经历", txt)
        self.assertIn("测试公司", txt)
        self.assertIn("教育背景", txt)
        self.assertIn("测试大学", txt)
        self.assertIn("技能", txt)
        self.assertIn("编程语言: Python, Java", txt)
        self.assertIn("  - 成就1", txt)

    def test_export_txt_empty(self):
        empty = ResumeData(name="空用户")
        txt = self.exporter.export_txt(empty)
        self.assertIn("空用户", txt)

    def test_export_html(self):
        html = self.exporter.export_html(self.resume, "modern")
        self.assertIn("<!DOCTYPE html>", html)
        self.assertIn("测试用户", html)
        self.assertIn("测试公司", html)

    def test_export_html_all_templates(self):
        for t in ["classic", "modern", "simple", "professional", "minimalist"]:
            html = self.exporter.export_html(self.resume, t)
            self.assertIn("<!DOCTYPE html>", html)
            self.assertIn("测试用户", html)


if __name__ == "__main__":
    unittest.main(verbosity=2)
