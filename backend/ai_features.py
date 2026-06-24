import json
from typing import List, Dict, Optional
from ai_module import get_ai_service, AIService
from models import ResumeData, WorkExperience


POLISH_SYSTEM_PROMPT = """你是一位专业的简历优化顾问，擅长将平淡的工作描述改写为有说服力、量化成果的专业表述。

改写原则：
1. 使用STAR法则（情境-任务-行动-结果）
2. 用动词开头，突出主动性
3. 尽可能量化成果（百分比、数字、金额等）
4. 突出个人贡献和影响力
5. 使用行业专业术语
6. 保持简洁，每条不超过30字

请直接输出改写后的内容，不要有多余的解释。"""


QUESTION_SYSTEM_PROMPT = """你是一位资深的简历顾问，善于通过提问引导用户挖掘更多有价值的经历细节。

当用户提供一段工作描述时，请提出3-5个有针对性的问题，帮助用户：
1. 明确具体的职责和行动
2. 挖掘可量化的成果
3. 识别关键的技术或软技能
4. 突出个人的独特贡献

请直接输出问题列表，每行一个问题，用数字编号。不要有多余的开场白。"""


SUMMARY_SYSTEM_PROMPT = """你是一位专业的简历撰写专家，擅长根据求职者的背景撰写有吸引力的个人简介（Professional Summary）。

写作要求：
1. 3-4句话，100-150字左右
2. 开头点明核心身份和经验年限
3. 突出2-3个核心技能或专业领域
4. 体现1-2个关键成就或亮点
5. 结尾体现职业目标或价值观
6. 使用专业、自信的语气
7. 避免空话套话，用具体信息支撑

请直接输出简介内容，不要有多余的解释。"""


SKILL_ANALYSIS_SYSTEM_PROMPT = """你是一位招聘专家，精通岗位需求分析和简历技能匹配。

请分析用户提供的职位描述（JD），并与用户已有的技能进行对比，输出以下内容：
1. matched_keywords: JD中要求的、用户已具备的技能关键词
2. missing_keywords: JD中要求的、用户缺失的重要技能关键词
3. suggestions: 3-5条具体的优化建议，帮助用户提升匹配度

请严格以JSON格式输出，不要有任何其他文字。格式如下：
{
  "matched_keywords": ["技能1", "技能2"],
  "missing_keywords": ["技能3", "技能4"],
  "suggestions": ["建议1", "建议2", "建议3"]
}"""


class ContentPolisher:
    def __init__(self, ai_service: Optional[AIService] = None):
        self.ai = ai_service or get_ai_service()
    
    def polish_description(self, description: str, context: Optional[str] = None) -> str:
        if not description or not description.strip():
            return ""
        
        user_msg = f"请润色以下工作描述，使其更专业、更有说服力：\n\n{description}"
        if context:
            user_msg += f"\n\n补充背景信息：{context}"
        
        messages = [
            {"role": "system", "content": POLISH_SYSTEM_PROMPT},
            {"role": "user", "content": user_msg},
        ]
        
        try:
            result = self.ai.chat(messages, temperature=0.7, max_tokens=1000)
            return result.strip()
        except Exception as e:
            return f"润色失败：{str(e)}"
    
    def polish_achievements(self, achievements: List[str], context: Optional[str] = None) -> List[str]:
        if not achievements:
            return []
        
        ach_text = "\n".join([f"{i+1}. {a}" for i, a in enumerate(achievements)])
        user_msg = f"请优化以下工作成就，使其更具体、更有冲击力，使用量化数据：\n\n{ach_text}"
        if context:
            user_msg += f"\n\n补充背景：{context}"
        
        messages = [
            {"role": "system", "content": POLISH_SYSTEM_PROMPT + "\n\n请输出优化后的条目，保持原来的编号，每行一条。"},
            {"role": "user", "content": user_msg},
        ]
        
        try:
            result = self.ai.chat(messages, temperature=0.7, max_tokens=1000)
            lines = [line.strip() for line in result.strip().split("\n") if line.strip()]
            polished = []
            for line in lines:
                for prefix in [f"{i}." for i in range(1, 20)] + [f"{i}、" for i in range(1, 20)] + ["- ", "• "]:
                    if line.startswith(prefix):
                        line = line[len(prefix):].strip()
                        break
                if line:
                    polished.append(line)
            return polished if polished else achievements
        except Exception:
            return achievements
    
    def generate_questions(self, description: str) -> List[str]:
        if not description or not description.strip():
            return []
        
        messages = [
            {"role": "system", "content": QUESTION_SYSTEM_PROMPT},
            {"role": "user", "content": f"用户的工作描述是：{description}\n\n请提出有针对性的问题，帮助用户挖掘更多细节。"},
        ]
        
        try:
            result = self.ai.chat(messages, temperature=0.8, max_tokens=800)
            lines = [line.strip() for line in result.strip().split("\n") if line.strip()]
            questions = []
            for line in lines:
                for prefix in [f"{i}." for i in range(1, 20)] + [f"{i}、" for i in range(1, 20)] + ["- ", "• "]:
                    if line.startswith(prefix):
                        line = line[len(prefix):].strip()
                        break
                if line and ("？" in line or "?" in line):
                    questions.append(line)
            return questions if questions else lines[:5]
        except Exception:
            return []
    
    def inject_keywords(self, description: str, keywords: List[str]) -> str:
        if not description or not keywords:
            return description or ""
        
        keywords_str = "、".join(keywords)
        user_msg = f"请将以下关键词自然地融入这段工作描述中：{keywords_str}\n\n原描述：{description}"
        
        messages = [
            {"role": "system", "content": POLISH_SYSTEM_PROMPT + "\n\n确保关键词自然融入，不显得生硬。"},
            {"role": "user", "content": user_msg},
        ]
        
        try:
            result = self.ai.chat(messages, temperature=0.6, max_tokens=800)
            return result.strip()
        except Exception:
            return description


class SummaryGenerator:
    def __init__(self, ai_service: Optional[AIService] = None):
        self.ai = ai_service or get_ai_service()
    
    def generate(self, resume: ResumeData, target_position: Optional[str] = None) -> str:
        info = self._extract_info(resume)
        
        user_msg = f"请为以下求职者撰写一份专业的个人简介：\n\n"
        user_msg += f"姓名：{resume.name}\n"
        user_msg += f"目标职位：{target_position or resume.title or '相关岗位'}\n"
        user_msg += f"\n工作经历：\n{info['work_summary']}\n"
        user_msg += f"\n教育背景：\n{info['edu_summary']}\n"
        user_msg += f"\n核心技能：\n{info['skills_summary']}\n"
        
        if info['project_summary']:
            user_msg += f"\n重要项目：\n{info['project_summary']}\n"
        
        user_msg += "\n请生成一份有吸引力的个人简介，突出核心优势和职业亮点。"
        
        messages = [
            {"role": "system", "content": SUMMARY_SYSTEM_PROMPT},
            {"role": "user", "content": user_msg},
        ]
        
        try:
            result = self.ai.chat(messages, temperature=0.7, max_tokens=500)
            return result.strip()
        except Exception as e:
            return f"生成失败：{str(e)}"
    
    def _extract_info(self, resume: ResumeData) -> Dict[str, str]:
        work_summary_parts = []
        for work in resume.work_experience[:3]:
            ach_text = "；".join(work.achievements[:3]) if work.achievements else work.description
            work_summary_parts.append(
                f"- {work.company} - {work.position}（{work.start_date}-{work.end_date or '至今'}）：{ach_text}"
            )
        work_summary = "\n".join(work_summary_parts) if work_summary_parts else "无"
        
        edu_summary_parts = []
        for edu in resume.education:
            edu_summary_parts.append(
                f"- {edu.school} - {edu.degree} {edu.major}"
            )
        edu_summary = "\n".join(edu_summary_parts) if edu_summary_parts else "无"
        
        skills_parts = []
        for skill in resume.skills:
            skills_parts.append(f"{skill.category}：{', '.join(skill.items[:5])}")
        skills_summary = "\n".join(skills_parts) if skills_parts else "无"
        
        project_summary_parts = []
        for proj in resume.projects[:2]:
            ach_text = "；".join(proj.achievements[:2]) if proj.achievements else proj.description
            project_summary_parts.append(f"- {proj.name}（{proj.role}）：{ach_text}")
        project_summary = "\n".join(project_summary_parts) if project_summary_parts else ""
        
        return {
            "work_summary": work_summary,
            "edu_summary": edu_summary,
            "skills_summary": skills_summary,
            "project_summary": project_summary,
        }


class SkillMatcher:
    def __init__(self, ai_service: Optional[AIService] = None):
        self.ai = ai_service or get_ai_service()
    
    def analyze(self, jd_text: str, user_skills: List[str], resume_summary: Optional[str] = None) -> Dict:
        if not jd_text or not jd_text.strip():
            return {
                "matched_keywords": [],
                "missing_keywords": [],
                "suggestions": ["请提供职位描述（JD）文本"],
                "match_score": 0,
            }
        
        skills_text = ", ".join(user_skills) if user_skills else "暂无技能信息"
        
        user_msg = f"职位描述（JD）：\n{jd_text}\n\n"
        user_msg += f"用户已有技能：{skills_text}\n"
        if resume_summary:
            user_msg += f"\n简历摘要：{resume_summary}\n"
        user_msg += "\n请分析匹配度并输出JSON结果。"
        
        messages = [
            {"role": "system", "content": SKILL_ANALYSIS_SYSTEM_PROMPT},
            {"role": "user", "content": user_msg},
        ]
        
        try:
            result = self.ai.chat(messages, temperature=0.3, max_tokens=1000)
            result = result.strip()
            
            if result.startswith("```json"):
                result = result[7:]
            if result.startswith("```"):
                result = result[3:]
            if result.endswith("```"):
                result = result[:-3]
            
            data = json.loads(result.strip())
            
            matched = data.get("matched_keywords", [])
            missing = data.get("missing_keywords", [])
            total = len(matched) + len(missing)
            match_score = int(len(matched) / total * 100) if total > 0 else 0
            
            return {
                "matched_keywords": matched,
                "missing_keywords": missing,
                "suggestions": data.get("suggestions", []),
                "match_score": match_score,
            }
        except Exception as e:
            return {
                "matched_keywords": [],
                "missing_keywords": [],
                "suggestions": [f"分析失败：{str(e)}"],
                "match_score": 0,
            }
    
    def extract_all_skills_from_resume(self, resume: ResumeData) -> List[str]:
        skills = []
        for skill_group in resume.skills:
            skills.extend(skill_group.items)
        for work in resume.work_experience:
            for tech in ["Python", "Java", "JavaScript", "React", "Vue", "Node.js", "MySQL", "Redis", "Docker", "Kubernetes"]:
                if tech.lower() in work.description.lower():
                    if tech not in skills:
                        skills.append(tech)
        for proj in resume.projects:
            skills.extend(proj.technologies)
        return list(set(skills))
