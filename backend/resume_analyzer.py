import re
from typing import Dict, List, Any, Optional
from models import ResumeData


class ResumeAnalyzer:
    ATS_KEYWORDS = {
        'frontend': ['React', 'Vue', 'JavaScript', 'TypeScript', 'HTML', 'CSS', 'Webpack', 'Vite',
                     'Next.js', 'Redux', 'Node.js', 'Sass', 'Tailwind', 'Angular', 'Jest',
                     '性能优化', '响应式设计', '前端工程化', '组件化', '微前端'],
        'backend': ['Python', 'Java', 'Go', 'Node.js', 'MySQL', 'Redis', 'MongoDB', 'PostgreSQL',
                    'Docker', 'Kubernetes', '微服务', 'RESTful API', 'GraphQL', '分布式',
                    '高并发', '消息队列', '缓存', '系统设计', '数据库优化'],
        'fullstack': ['React', 'Vue', 'Node.js', 'Python', 'MongoDB', 'Express', 'RESTful API',
                      '全栈', '前后端', '数据库', 'Docker', 'CI/CD'],
        'data': ['Python', 'SQL', '机器学习', '深度学习', 'TensorFlow', 'PyTorch', '数据分析',
                 '数据挖掘', '统计学', 'Tableau', 'Power BI', 'Hadoop', 'Spark', 'ETL'],
        'product': ['产品经理', '需求分析', '用户研究', '竞品分析', 'PRD', '原型设计',
                    'Axure', 'Figma', '项目管理', '敏捷开发', '用户增长', '数据分析'],
        'design': ['UI设计', 'UX设计', 'Figma', 'Sketch', 'Adobe XD', 'Photoshop',
                   'Illustrator', '交互设计', '视觉设计', '用户体验', '设计系统', '动效设计'],
    }

    ACTION_VERBS = ['主导', '负责', '设计', '开发', '优化', '实现', '搭建', '推动',
                    '带领', '管理', '重构', '提升', '降低', '增加', '减少', '提高',
                    'led', 'designed', 'developed', 'optimized', 'built', 'managed',
                    'improved', 'reduced', 'increased', 'implemented', 'architected']

    QUANTIFIABLE_PATTERNS = [
        r'\d+%', r'\d+\+', r'\d+\s*万', r'\d+\s*亿', r'\d+\s*K', r'\d+\s*M',
        r'\d+\s*倍', r'\d+\s*个', r'\d+\s*项', r'\d+\s*人', r'\d+\s*%',
        r'\d+\.\d+%?', r'\d+%?\s*(?:up|down|提升|下降|增长|减少)',
    ]

    def analyze(self, resume: ResumeData, jd_text: str = '') -> Dict[str, Any]:
        result = {
            'ats_score': self.calculate_ats_score(resume, jd_text),
            'content_analysis': self.analyze_content(resume),
            'skill_analysis': self.analyze_skills(resume),
            'achievement_analysis': self.analyze_achievements(resume),
            'suggestions': self.generate_suggestions(resume, jd_text),
        }
        return result

    def calculate_ats_score(self, resume: ResumeData, jd_text: str = '') -> Dict[str, Any]:
        score = 0
        max_score = 100
        breakdown = {}

        if resume.name:
            score += 5
        breakdown['has_name'] = 5 if resume.name else 0

        if resume.title:
            score += 5
        breakdown['has_title'] = 5 if resume.title else 0

        if resume.summary and len(resume.summary) >= 50:
            score += 10
        elif resume.summary:
            score += 5
        breakdown['has_summary'] = min(10, len(resume.summary) // 5 if resume.summary else 0)

        contact = resume.contact
        contact_score = 0
        if contact.email:
            contact_score += 5
        if contact.phone:
            contact_score += 5
        if contact.linkedin or contact.github or contact.website:
            contact_score += 5
        score += contact_score
        breakdown['contact_completeness'] = contact_score

        work_count = len(resume.work_experience)
        if work_count >= 3:
            score += 15
        elif work_count >= 2:
            score += 10
        elif work_count >= 1:
            score += 5
        breakdown['work_experience_count'] = min(15, work_count * 5)

        total_achievements = 0
        quantified_count = 0
        action_verb_count = 0
        for work in resume.work_experience:
            total_achievements += len(work.achievements)
            for ach in work.achievements:
                if self._is_quantified(ach):
                    quantified_count += 1
                if self._has_action_verb(ach):
                    action_verb_count += 1

        if total_achievements >= 5:
            score += 10
        elif total_achievements >= 3:
            score += 6
        elif total_achievements >= 1:
            score += 3
        breakdown['achievements_count'] = min(10, total_achievements * 2)

        if quantified_count >= 3:
            score += 10
        elif quantified_count >= 1:
            score += 5
        breakdown['quantified_achievements'] = min(10, quantified_count * 3)

        if action_verb_count >= 5:
            score += 5
        elif action_verb_count >= 3:
            score += 3
        breakdown['action_verbs'] = min(5, action_verb_count)

        edu_count = len(resume.education)
        if edu_count >= 1:
            score += 5
        breakdown['has_education'] = 5 if edu_count > 0 else 0

        skill_count = sum(len(s.items) for s in resume.skills)
        if skill_count >= 15:
            score += 10
        elif skill_count >= 10:
            score += 7
        elif skill_count >= 5:
            score += 4
        breakdown['skill_count'] = min(10, skill_count // 2)

        project_count = len(resume.projects)
        if project_count >= 3:
            score += 10
        elif project_count >= 2:
            score += 7
        elif project_count >= 1:
            score += 4
        breakdown['project_count'] = min(10, project_count * 3)

        if jd_text:
            jd_keywords = self._extract_jd_keywords(jd_text)
            all_skills = self._extract_all_skills(resume)
            matched = sum(1 for kw in jd_keywords if any(
                kw.lower() in s.lower() for s in all_skills
            ))
            if jd_keywords:
                jd_match_ratio = matched / len(jd_keywords)
                jd_score = int(jd_match_ratio * 10)
                score += jd_score
                breakdown['jd_match'] = jd_score
            else:
                breakdown['jd_match'] = 0
        else:
            breakdown['jd_match'] = 0

        score = min(score, max_score)

        grade = 'A' if score >= 90 else 'B' if score >= 75 else 'C' if score >= 60 else 'D'

        return {
            'total_score': score,
            'max_score': max_score,
            'grade': grade,
            'breakdown': breakdown,
            'total_achievements': total_achievements,
            'quantified_count': quantified_count,
            'action_verb_count': action_verb_count,
        }

    def analyze_content(self, resume: ResumeData) -> Dict[str, Any]:
        total_chars = 0
        total_words = 0

        if resume.summary:
            total_chars += len(resume.summary)
            total_words += len(resume.summary.split())

        for work in resume.work_experience:
            if work.description:
                total_chars += len(work.description)
                total_words += len(work.description.split())
            for ach in work.achievements:
                total_chars += len(ach)
                total_words += len(ach.split())

        for proj in resume.projects:
            if proj.description:
                total_chars += len(proj.description)
                total_words += len(proj.description.split())
            for ach in proj.achievements:
                total_chars += len(ach)
                total_words += len(ach.split())

        sections_filled = 0
        total_sections = 6

        if resume.name and resume.title:
            sections_filled += 1
        if resume.summary:
            sections_filled += 1
        if resume.work_experience:
            sections_filled += 1
        if resume.education:
            sections_filled += 1
        if resume.projects:
            sections_filled += 1
        if resume.skills:
            sections_filled += 1

        return {
            'total_characters': total_chars,
            'total_words': total_words,
            'sections_filled': sections_filled,
            'total_sections': total_sections,
            'completeness_percentage': int((sections_filled / total_sections) * 100),
        }

    def analyze_skills(self, resume: ResumeData) -> Dict[str, Any]:
        categories = []
        total_skills = 0
        category_distribution = []

        for skill in resume.skills:
            count = len(skill.items)
            total_skills += count
            category_distribution.append({
                'category': skill.category,
                'count': count,
                'percentage': 0
            })

        if total_skills > 0:
            for item in category_distribution:
                item['percentage'] = int((item['count'] / total_skills) * 100)

        all_skills = self._extract_all_skills(resume)

        top_categories = sorted(
            category_distribution, key=lambda x: x['count'], reverse=True
        )[:5]

        return {
            'total_skills': total_skills,
            'category_count': len(resume.skills),
            'category_distribution': category_distribution,
            'top_categories': top_categories,
            'all_skills': all_skills,
        }

    def analyze_achievements(self, resume: ResumeData) -> Dict[str, Any]:
        work_achievements = 0
        project_achievements = 0
        quantified_work = 0
        quantified_project = 0
        avg_ach_per_work = 0
        avg_ach_per_project = 0

        for work in resume.work_experience:
            work_achievements += len(work.achievements)
            for ach in work.achievements:
                if self._is_quantified(ach):
                    quantified_work += 1

        for proj in resume.projects:
            project_achievements += len(proj.achievements)
            for ach in proj.achievements:
                if self._is_quantified(ach):
                    quantified_project += 1

        if resume.work_experience:
            avg_ach_per_work = round(work_achievements / len(resume.work_experience), 1)
        if resume.projects:
            avg_ach_per_project = round(project_achievements / len(resume.projects), 1)

        total = work_achievements + project_achievements
        total_quantified = quantified_work + quantified_project
        quantified_ratio = int((total_quantified / total) * 100) if total > 0 else 0

        has_description_count = sum(
            1 for w in resume.work_experience if w.description
        )
        description_ratio = int(
            (has_description_count / len(resume.work_experience)) * 100
        ) if resume.work_experience else 0

        duty_vs_achievement = {
            'description_chars': sum(
                len(w.description) for w in resume.work_experience if w.description
            ),
            'achievement_chars': sum(
                sum(len(a) for a in w.achievements)
                for w in resume.work_experience
            ),
        }
        total = duty_vs_achievement['description_chars'] + duty_vs_achievement['achievement_chars']
        if total > 0:
            duty_vs_achievement['description_percentage'] = int(
                (duty_vs_achievement['description_chars'] / total) * 100
            )
            duty_vs_achievement['achievement_percentage'] = int(
                (duty_vs_achievement['achievement_chars'] / total) * 100
            )
        else:
            duty_vs_achievement['description_percentage'] = 0
            duty_vs_achievement['achievement_percentage'] = 0

        return {
            'total_achievements': work_achievements + project_achievements,
            'work_achievements': work_achievements,
            'project_achievements': project_achievements,
            'quantified_total': total_quantified,
            'quantified_work': quantified_work,
            'quantified_project': quantified_project,
            'quantified_ratio': quantified_ratio,
            'avg_per_work': avg_ach_per_work,
            'avg_per_project': avg_ach_per_project,
            'description_coverage': description_ratio,
            'duty_vs_achievement': duty_vs_achievement,
        }

    def generate_suggestions(
        self, resume: ResumeData, jd_text: str = ''
    ) -> List[Dict[str, str]]:
        suggestions = []

        if not resume.summary:
            suggestions.append({
                'type': 'high',
                'category': 'summary',
                'title': '添加个人简介',
                'message': '个人简介是HR第一眼看到的内容，建议添加100-200字的专业简介，突出核心优势和求职目标。'
            })
        elif len(resume.summary) < 50:
            suggestions.append({
                'type': 'medium',
                'category': 'summary',
                'title': '丰富个人简介',
                'message': '当前个人简介较短，建议扩展到100-200字，包含：行业经验、核心技能、主要成就、职业方向。'
            })

        if len(resume.work_experience) == 0:
            suggestions.append({
                'type': 'high',
                'category': 'experience',
                'title': '添加工作经历',
                'message': '工作经历是简历最重要的部分，请添加至少1-3段相关的工作经历。'
            })
        elif len(resume.work_experience) < 2:
            suggestions.append({
                'type': 'medium',
                'category': 'experience',
                'title': '补充更多工作经历',
                'message': '建议添加2-4段相关的工作经历，展示职业成长路径。'
            })

        total_ach = sum(len(w.achievements) for w in resume.work_experience)
        if total_ach == 0:
            suggestions.append({
                'type': 'high',
                'category': 'achievements',
                'title': '添加工作成就',
                'message': '成就比职责更有说服力。为每段工作经历添加3-5条量化的成就描述。'
            })
        elif total_ach < 3:
            suggestions.append({
                'type': 'medium',
                'category': 'achievements',
                'title': '增加成就数量',
                'message': f'当前只有{total_ach}条成就，建议每段经历添加3-5条，使用"动词+成果+数据"的结构。'
            })

        quantified_count = 0
        for work in resume.work_experience:
            for ach in work.achievements:
                if self._is_quantified(ach):
                    quantified_count += 1

        if total_ach > 0 and quantified_count == 0:
            suggestions.append({
                'type': 'high',
                'category': 'quantify',
                'title': '量化你的成就',
                'message': '没有量化数据的成就缺乏说服力。尝试用数字、百分比、金额等来量化你的成果。例如："提升性能30%"、"节省成本20万"。'
            })
        elif total_ach > 0 and quantified_count < total_ach // 2:
            suggestions.append({
                'type': 'medium',
                'category': 'quantify',
                'title': '增加量化数据',
                'message': f'{total_ach}条成就中只有{quantified_count}条有数据支撑。建议至少70%的成就包含量化数据。'
            })

        if len(resume.skills) == 0:
            suggestions.append({
                'type': 'high',
                'category': 'skills',
                'title': '添加技能列表',
                'message': '技能是ATS系统筛选的关键。请按类别组织你的技能，如：前端框架、后端语言、工具等。'
            })

        if len(resume.projects) == 0:
            suggestions.append({
                'type': 'medium',
                'category': 'projects',
                'title': '添加项目经历',
                'message': '项目经历能展示你的实战能力。建议添加2-3个有代表性的项目，突出你的角色和贡献。'
            })

        if not resume.contact.email or not resume.contact.phone:
            suggestions.append({
                'type': 'high',
                'category': 'contact',
                'title': '完善联系方式',
                'message': '请确保邮箱和电话填写完整，这是HR联系你的唯一方式。'
            })

        if len(resume.education) == 0:
            suggestions.append({
                'type': 'medium',
                'category': 'education',
                'title': '添加教育背景',
                'message': '教育背景是简历的基本要素，请添加你的最高学历信息。'
            })

        if jd_text:
            jd_keywords = self._extract_jd_keywords(jd_text)
            all_skills = self._extract_all_skills(resume)
            missing = [kw for kw in jd_keywords if not any(
                kw.lower() in s.lower() for s in all_skills
            )]
            if missing:
                suggestions.append({
                    'type': 'high',
                    'category': 'jd_match',
                    'title': '补充JD关键词',
                    'message': f'缺少 {len(missing)} 个JD关键词：{", ".join(missing[:5])}... 建议在技能或经历中体现这些关键词。'
                })

        return suggestions

    def _is_quantified(self, text: str) -> bool:
        if not text:
            return False
        for pattern in self.QUANTIFIABLE_PATTERNS:
            if re.search(pattern, text):
                return True
        return False

    def _has_action_verb(self, text: str) -> bool:
        if not text:
            return False
        text_lower = text.lower()
        return any(verb.lower() in text_lower for verb in self.ACTION_VERBS)

    def _extract_all_skills(self, resume: ResumeData) -> List[str]:
        skills = []
        for skill_cat in resume.skills:
            skills.extend(skill_cat.items)
        for proj in resume.projects:
            skills.extend(proj.technologies)
        return skills

    def _extract_jd_keywords(self, jd_text: str) -> List[str]:
        keywords = set()
        jd_lower = jd_text.lower()
        for category_skills in self.ATS_KEYWORDS.values():
            for skill in category_skills:
                if skill.lower() in jd_lower:
                    keywords.add(skill)
        return list(keywords)


class JobSuggestionEngine:
    JOB_DATABASE = {
        '前端开发工程师': {
            'aliases': ['前端', 'frontend', 'front-end', 'web前端', 'Web前端'],
            'common_responsibilities': [
                '负责公司产品的前端架构设计与开发',
                '参与需求分析与技术方案设计',
                '优化前端性能，提升用户体验',
                '推动前端工程化建设与规范制定',
                '与产品、设计、后端团队紧密协作',
                '负责核心业务模块的开发与维护',
                '进行技术调研与新技术引入',
            ],
            'common_achievements': [
                '主导XX系统重构，页面加载速度提升X%',
                '搭建前端监控系统，线上问题发现效率提升X%',
                '封装XX通用组件，提高团队开发效率X%',
                '推动工程化建设，构建时间从X分钟缩短至X分钟',
                '带领X人团队完成XX项目，按期交付',
            ],
            'key_skills': ['React', 'Vue', 'TypeScript', 'Webpack', 'Vite', 'Node.js'],
        },
        '后端开发工程师': {
            'aliases': ['后端', 'backend', 'back-end', '服务端', 'Java开发', 'Python开发'],
            'common_responsibilities': [
                '负责后端系统的架构设计与核心功能开发',
                '设计并实现高可用、高性能的服务端系统',
                '参与技术方案评审与代码审查',
                '优化系统性能，解决线上问题',
                '与前端、产品团队协作，推动项目落地',
                '负责数据库设计与性能优化',
                '编写技术文档与接口文档',
            ],
            'common_achievements': [
                '设计并实现XX系统，支撑日均X万请求',
                '优化XX接口响应时间，从Xms降至Xms',
                '重构XX模块，代码可维护性大幅提升',
                '引入XX技术栈，团队效率提升X%',
                '推动微服务改造，系统可用性达到99.9%',
            ],
            'key_skills': ['Java', 'Python', 'Go', 'MySQL', 'Redis', 'Docker', 'Kubernetes'],
        },
        '产品经理': {
            'aliases': ['产品', 'PM', 'Product Manager', '产品策划'],
            'common_responsibilities': [
                '负责产品规划与需求管理',
                '进行用户调研与竞品分析',
                '撰写产品需求文档（PRD）与原型设计',
                '协调研发、设计、运营等团队推动项目落地',
                '跟踪产品数据，持续优化产品体验',
                '参与产品战略规划与 roadmap 制定',
            ],
            'common_achievements': [
                '主导XX产品从0到1，用户量突破X万',
                '优化核心流程，转化率提升X%',
                '推动XX功能上线，日活增长X%',
                '建立产品数据监控体系，决策效率提升',
                '带领X人产品团队完成多个重点项目',
            ],
            'key_skills': ['Axure', 'Figma', '数据分析', '需求分析', '项目管理', '用户研究'],
        },
        'UI/UX设计师': {
            'aliases': ['UI设计', 'UX设计', '设计师', '视觉设计', '交互设计'],
            'common_responsibilities': [
                '负责产品的UI/UX设计工作',
                '制定设计规范与组件库',
                '参与用户研究与可用性测试',
                '与产品、开发团队紧密协作推进项目',
                '进行视觉设计与交互设计',
                '持续优化产品的用户体验',
            ],
            'common_achievements': [
                '主导XX产品改版，用户满意度提升X%',
                '搭建XX设计系统，提升团队设计效率X%',
                '设计XX功能，用户转化率提升X%',
                '建立设计规范，覆盖XX+组件',
                '推动设计协作流程优化，交付效率提升',
            ],
            'key_skills': ['Figma', 'Sketch', 'Adobe XD', 'Photoshop', 'Illustrator', '动效设计'],
        },
        '数据分析师': {
            'aliases': ['数据分析', 'DA', 'Data Analyst', '数据运营'],
            'common_responsibilities': [
                '负责业务数据的收集、清洗与分析',
                '搭建数据指标体系与报表系统',
                '进行专题分析，输出可落地的业务建议',
                '与业务团队紧密配合，驱动业务增长',
                '维护数据仓库与数据模型',
                '制作数据可视化报告',
            ],
            'common_achievements': [
                '搭建XX指标体系，覆盖XX+业务指标',
                '通过分析发现XX优化点，带来X%增长',
                '构建用户分层模型，精准营销转化率提升X%',
                '自动化XX报表，节省X人天/月',
                '推动数据驱动决策文化建设',
            ],
            'key_skills': ['SQL', 'Python', 'Excel', 'Tableau', 'Power BI', '统计学'],
        },
    }

    def match_job(self, position_keyword: str) -> Optional[Dict[str, Any]]:
        if not position_keyword:
            return None
        keyword_lower = position_keyword.lower().strip()

        for job_name, job_info in self.JOB_DATABASE.items():
            if keyword_lower == job_name.lower():
                return {'name': job_name, **job_info}
            for alias in job_info['aliases']:
                if alias.lower() in keyword_lower or keyword_lower in alias.lower():
                    return {'name': job_name, **job_info}

        return None

    def suggest_positions(self, keyword: str, limit: int = 5) -> List[str]:
        if not keyword:
            return list(self.JOB_DATABASE.keys())[:limit]
        keyword_lower = keyword.lower()
        matches = []
        for job_name, job_info in self.JOB_DATABASE.items():
            if keyword_lower in job_name.lower():
                matches.append(job_name)
                continue
            for alias in job_info['aliases']:
                if keyword_lower in alias.lower():
                    matches.append(job_name)
                    break
        return matches[:limit]

    def get_responsibilities(self, position_keyword: str) -> List[str]:
        job = self.match_job(position_keyword)
        if job:
            return job['common_responsibilities']
        return []

    def get_achievements_template(self, position_keyword: str) -> List[str]:
        job = self.match_job(position_keyword)
        if job:
            return job['common_achievements']
        return []

    def get_key_skills(self, position_keyword: str) -> List[str]:
        job = self.match_job(position_keyword)
        if job:
            return job['key_skills']
        return []
