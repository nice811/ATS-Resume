from typing import Dict, List
from models import ResumeData


class TemplateEngine:
    def __init__(self):
        self.templates = {
            "classic": ClassicTemplate(),
            "modern": ModernTemplate(),
            "simple": SimpleTemplate(),
            "professional": ProfessionalTemplate(),
            "minimalist": MinimalistTemplate(),
        }

    def render(self, resume_data: ResumeData, template_name: str = "classic") -> str:
        if template_name not in self.templates:
            template_name = "classic"
        return self.templates[template_name].render(resume_data)

    def get_template_list(self) -> List[Dict[str, str]]:
        return [
            {"id": "classic", "name": "经典风格", "description": "传统专业的简历布局，适合大多数行业"},
            {"id": "modern", "name": "现代风格", "description": "清新现代的设计，适合科技和创意行业"},
            {"id": "simple", "name": "简洁风格", "description": "极简设计，突出内容本身"},
            {"id": "professional", "name": "专业风格", "description": "严谨专业，适合金融、法律等行业"},
            {"id": "minimalist", "name": "极简风格", "description": "最精简，适合经验丰富的专业人士"},
        ]


class BaseTemplate:
    def render(self, data: ResumeData) -> str:
        raise NotImplementedError

    def _escape_html(self, text: str) -> str:
        if not text:
            return ""
        return (
            text.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace('"', "&quot;")
            .replace("'", "&#39;")
        )

    def _render_contact(self, contact) -> str:
        items = []
        if contact.email:
            items.append(f'<span class="contact-item">📧 {self._escape_html(contact.email)}</span>')
        if contact.phone:
            items.append(f'<span class="contact-item">📱 {self._escape_html(contact.phone)}</span>')
        if contact.linkedin:
            items.append(f'<span class="contact-item">💼 {self._escape_html(contact.linkedin)}</span>')
        if contact.github:
            items.append(f'<span class="contact-item">💻 {self._escape_html(contact.github)}</span>')
        if contact.website:
            items.append(f'<span class="contact-item">🌐 {self._escape_html(contact.website)}</span>')
        if contact.address:
            items.append(f'<span class="contact-item">📍 {self._escape_html(contact.address)}</span>')
        return " | ".join(items) if items else ""

    def _render_skills(self, skills) -> str:
        if not skills:
            return ""
        sections = []
        for skill in skills:
            items = ", ".join(self._escape_html(item) for item in skill.items)
            sections.append(
                f'<div class="skill-category">'
                f'<strong>{self._escape_html(skill.category)}:</strong> '
                f'{items}'
                f'</div>'
            )
        return "\n".join(sections)

    def _render_work_experience(self, work_experience) -> str:
        if not work_experience:
            return ""
        items = []
        for work in work_experience:
            end_date = "至今" if work.current else work.end_date
            achievements_html = ""
            if work.achievements:
                ach_list = "".join(
                    f"<li>{self._escape_html(a)}</li>" for a in work.achievements
                )
                achievements_html = f"<ul>{ach_list}</ul>"
            desc_html = f"<p>{self._escape_html(work.description)}</p>" if work.description else ""
            items.append(
                f'<div class="work-item">'
                f'<div class="work-header">'
                f'<h3>{self._escape_html(work.position)}</h3>'
                f'<span class="date">{self._escape_html(work.start_date)} - {self._escape_html(end_date)}</span>'
                f'</div>'
                f'<div class="company">{self._escape_html(work.company)}</div>'
                f'{desc_html}'
                f'{achievements_html}'
                f'</div>'
            )
        return "\n".join(items)

    def _render_education(self, education) -> str:
        if not education:
            return ""
        items = []
        for edu in education:
            gpa_html = f' | GPA: {self._escape_html(edu.gpa)}' if edu.gpa else ""
            desc_html = f"<p>{self._escape_html(edu.description)}</p>" if edu.description else ""
            items.append(
                f'<div class="edu-item">'
                f'<div class="edu-header">'
                f'<h3>{self._escape_html(edu.school)}</h3>'
                f'<span class="date">{self._escape_html(edu.start_date)} - {self._escape_html(edu.end_date)}</span>'
                f'</div>'
                f'<div class="degree">{self._escape_html(edu.degree)} - {self._escape_html(edu.major)}{gpa_html}</div>'
                f'{desc_html}'
                f'</div>'
            )
        return "\n".join(items)

    def _render_projects(self, projects) -> str:
        if not projects:
            return ""
        items = []
        for proj in projects:
            tech_html = ""
            if proj.technologies:
                tech_html = (
                    '<div class="technologies">技术栈: '
                    + ", ".join(self._escape_html(t) for t in proj.technologies)
                    + "</div>"
                )
            achievements_html = ""
            if proj.achievements:
                ach_list = "".join(
                    f"<li>{self._escape_html(a)}</li>" for a in proj.achievements
                )
                achievements_html = f"<ul>{ach_list}</ul>"
            link_html = (
                f'<a href="{self._escape_html(proj.link)}" class="project-link">{self._escape_html(proj.link)}</a>'
                if proj.link
                else ""
            )
            desc_html = f"<p>{self._escape_html(proj.description)}</p>" if proj.description else ""
            items.append(
                f'<div class="project-item">'
                f'<div class="project-header">'
                f'<h3>{self._escape_html(proj.name)}</h3>'
                f'<span class="date">{self._escape_html(proj.start_date)} - {self._escape_html(proj.end_date)}</span>'
                f'</div>'
                f'<div class="role">{self._escape_html(proj.role)} {link_html}</div>'
                f'{desc_html}'
                f'{achievements_html}'
                f'{tech_html}'
                f'</div>'
            )
        return "\n".join(items)

    def _render_awards(self, awards) -> str:
        if not awards:
            return ""
        items = []
        for award in awards:
            desc_html = f"<p>{self._escape_html(award.description)}</p>" if award.description else ""
            items.append(
                f'<div class="award-item">'
                f'<div class="award-header">'
                f'<strong>{self._escape_html(award.name)}</strong>'
                f' - {self._escape_html(award.issuer)}'
                f'<span class="date">{self._escape_html(award.date)}</span>'
                f'</div>'
                f'{desc_html}'
                f'</div>'
            )
        return "\n".join(items)

    def _render_languages(self, languages) -> str:
        if not languages:
            return ""
        items = ", ".join(
            f'{self._escape_html(l.name)} ({self._escape_html(l.level)})' for l in languages
        )
        return f"<p>{items}</p>"


class ClassicTemplate(BaseTemplate):
    def render(self, data: ResumeData) -> str:
        contact_html = self._render_contact(data.contact)
        summary_html = f"<p>{self._escape_html(data.summary)}</p>" if data.summary else ""
        work_html = self._render_work_experience(data.work_experience)
        edu_html = self._render_education(data.education)
        proj_html = self._render_projects(data.projects)
        skills_html = self._render_skills(data.skills)
        awards_html = self._render_awards(data.awards)
        lang_html = self._render_languages(data.languages)

        work_section = f'<section><h2>工作经历</h2>{work_html}</section>' if work_html else ""
        edu_section = f'<section><h2>教育背景</h2>{edu_html}</section>' if edu_html else ""
        proj_section = f'<section><h2>项目经历</h2>{proj_html}</section>' if proj_html else ""
        skills_section = f'<section><h2>技能</h2>{skills_html}</section>' if skills_html else ""
        awards_section = f'<section><h2>奖项证书</h2>{awards_html}</section>' if awards_html else ""
        lang_section = f'<section><h2>语言能力</h2>{lang_html}</section>' if lang_html else ""
        summary_section = f'<section class="summary"><h2>个人简介</h2>{summary_html}</section>' if summary_html else ""

        return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<title>{self._escape_html(data.name)} - 简历</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: 'Times New Roman', 'SimSun', serif; font-size: 12pt; line-height: 1.6; color: #333; max-width: 800px; margin: 0 auto; padding: 40px 50px; }}
  .header {{ text-align: center; margin-bottom: 25px; padding-bottom: 15px; border-bottom: 2px solid #333; }}
  .header h1 {{ font-size: 28pt; margin-bottom: 8px; color: #222; }}
  .header .title {{ font-size: 14pt; color: #555; margin-bottom: 10px; }}
  .contact-info {{ font-size: 10pt; color: #666; }}
  .contact-item {{ margin: 0 8px; }}
  section {{ margin-bottom: 20px; }}
  h2 {{ font-size: 14pt; color: #222; margin-bottom: 10px; padding-bottom: 5px; border-bottom: 1px solid #ccc; text-transform: uppercase; letter-spacing: 1px; }}
  h3 {{ font-size: 12pt; color: #333; }}
  .work-item, .edu-item, .project-item {{ margin-bottom: 15px; }}
  .work-header, .edu-header, .project-header {{ display: flex; justify-content: space-between; align-items: baseline; }}
  .company, .degree, .role {{ color: #555; font-style: italic; margin-bottom: 5px; }}
  .date {{ font-size: 10pt; color: #777; }}
  ul {{ margin-left: 20px; margin-top: 5px; }}
  li {{ margin-bottom: 3px; }}
  .skill-category {{ margin-bottom: 5px; }}
  .award-item {{ margin-bottom: 8px; }}
  .award-header {{ display: flex; justify-content: space-between; }}
  .summary p {{ text-align: justify; }}
  @media print {{ body {{ padding: 20px; }} }}
</style>
</head>
<body>
  <header class="header">
    <h1>{self._escape_html(data.name)}</h1>
    <div class="title">{self._escape_html(data.title)}</div>
    <div class="contact-info">{contact_html}</div>
  </header>
  {summary_section}
  {work_section}
  {proj_section}
  {edu_section}
  {skills_section}
  {awards_section}
  {lang_section}
</body>
</html>"""


class ModernTemplate(BaseTemplate):
    def render(self, data: ResumeData) -> str:
        contact_html = self._render_contact(data.contact)
        summary_html = f"<p>{self._escape_html(data.summary)}</p>" if data.summary else ""
        work_html = self._render_work_experience(data.work_experience)
        edu_html = self._render_education(data.education)
        proj_html = self._render_projects(data.projects)
        skills_html = self._render_skills(data.skills)
        awards_html = self._render_awards(data.awards)
        lang_html = self._render_languages(data.languages)

        work_section = f'<section><h2>工作经历</h2>{work_html}</section>' if work_html else ""
        edu_section = f'<section><h2>教育背景</h2>{edu_html}</section>' if edu_html else ""
        proj_section = f'<section><h2>项目经历</h2>{proj_html}</section>' if proj_html else ""
        skills_section = f'<section><h2>技能</h2>{skills_html}</section>' if skills_html else ""
        awards_section = f'<section><h2>奖项证书</h2>{awards_html}</section>' if awards_html else ""
        lang_section = f'<section><h2>语言能力</h2>{lang_html}</section>' if lang_html else ""
        summary_section = f'<section class="summary">{summary_html}</section>' if summary_html else ""

        return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<title>{self._escape_html(data.name)} - 简历</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Microsoft YaHei', sans-serif; font-size: 12pt; line-height: 1.6; color: #2d3748; max-width: 850px; margin: 0 auto; }}
  .container {{ display: flex; flex-direction: column; }}
  .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 40px 50px; }}
  .header h1 {{ font-size: 32px; margin-bottom: 5px; }}
  .header .title {{ font-size: 16px; opacity: 0.9; margin-bottom: 15px; }}
  .contact-info {{ font-size: 12px; opacity: 0.95; }}
  .contact-item {{ display: inline-block; margin-right: 20px; margin-bottom: 5px; }}
  .content {{ padding: 30px 50px; }}
  section {{ margin-bottom: 25px; }}
  h2 {{ font-size: 18px; color: #4a5568; margin-bottom: 12px; padding-left: 12px; border-left: 4px solid #667eea; }}
  h3 {{ font-size: 15px; color: #2d3748; }}
  .work-item, .edu-item, .project-item {{ margin-bottom: 18px; padding-left: 15px; border-left: 2px solid #e2e8f0; }}
  .work-header, .edu-header, .project-header {{ display: flex; justify-content: space-between; align-items: baseline; }}
  .company, .degree, .role {{ color: #667eea; font-weight: 500; margin-bottom: 6px; }}
  .date {{ font-size: 11px; color: #a0aec0; background: #f7fafc; padding: 2px 8px; border-radius: 4px; }}
  ul {{ margin-left: 20px; margin-top: 8px; }}
  li {{ margin-bottom: 4px; }}
  .skill-category {{ margin-bottom: 8px; background: #f7fafc; padding: 8px 12px; border-radius: 6px; }}
  .skill-category strong {{ color: #667eea; }}
  .award-item {{ margin-bottom: 10px; padding: 8px 12px; background: #f7fafc; border-radius: 6px; }}
  .award-header {{ display: flex; justify-content: space-between; }}
  .summary p {{ text-align: justify; background: #f7fafc; padding: 15px; border-radius: 8px; }}
  .technologies {{ font-size: 11px; color: #718096; margin-top: 6px; }}
  .project-link {{ color: #667eea; text-decoration: none; }}
  @media print {{
    .header {{ -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
    body {{ max-width: 100%; }}
  }}
</style>
</head>
<body>
  <div class="container">
    <header class="header">
      <h1>{self._escape_html(data.name)}</h1>
      <div class="title">{self._escape_html(data.title)}</div>
      <div class="contact-info">{contact_html}</div>
    </header>
    <div class="content">
      {summary_section}
      {work_section}
      {proj_section}
      {edu_section}
      {skills_section}
      {awards_section}
      {lang_section}
    </div>
  </div>
</body>
</html>"""


class SimpleTemplate(BaseTemplate):
    def render(self, data: ResumeData) -> str:
        contact_html = self._render_contact(data.contact)
        summary_html = f"<p>{self._escape_html(data.summary)}</p>" if data.summary else ""
        work_html = self._render_work_experience(data.work_experience)
        edu_html = self._render_education(data.education)
        proj_html = self._render_projects(data.projects)
        skills_html = self._render_skills(data.skills)
        awards_html = self._render_awards(data.awards)
        lang_html = self._render_languages(data.languages)

        work_section = f'<section><h2>工作经历</h2>{work_html}</section>' if work_html else ""
        edu_section = f'<section><h2>教育背景</h2>{edu_html}</section>' if edu_html else ""
        proj_section = f'<section><h2>项目经历</h2>{proj_html}</section>' if proj_html else ""
        skills_section = f'<section><h2>技能</h2>{skills_html}</section>' if skills_html else ""
        awards_section = f'<section><h2>奖项证书</h2>{awards_html}</section>' if awards_html else ""
        lang_section = f'<section><h2>语言能力</h2>{lang_html}</section>' if lang_html else ""
        summary_section = f'<section class="summary"><h2>个人简介</h2>{summary_html}</section>' if summary_html else ""

        return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<title>{self._escape_html(data.name)} - 简历</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: Arial, 'Microsoft YaHei', sans-serif; font-size: 12pt; line-height: 1.5; color: #000; max-width: 750px; margin: 0 auto; padding: 30px 40px; }}
  .header {{ margin-bottom: 20px; }}
  .header h1 {{ font-size: 24pt; margin-bottom: 5px; }}
  .header .title {{ font-size: 12pt; color: #555; margin-bottom: 10px; }}
  .contact-info {{ font-size: 10pt; color: #555; }}
  .contact-item {{ margin-right: 15px; }}
  section {{ margin-bottom: 18px; }}
  h2 {{ font-size: 13pt; margin-bottom: 8px; }}
  h3 {{ font-size: 12pt; }}
  .work-item, .edu-item, .project-item {{ margin-bottom: 12px; }}
  .work-header, .edu-header, .project-header {{ display: flex; justify-content: space-between; }}
  .company, .degree, .role {{ color: #555; margin-bottom: 4px; }}
  .date {{ font-size: 10pt; color: #777; }}
  ul {{ margin-left: 20px; margin-top: 4px; }}
  li {{ margin-bottom: 2px; }}
  .skill-category {{ margin-bottom: 5px; }}
  .award-item {{ margin-bottom: 6px; }}
  .award-header {{ display: flex; justify-content: space-between; }}
  @media print {{ body {{ padding: 15px; }} }}
</style>
</head>
<body>
  <header class="header">
    <h1>{self._escape_html(data.name)}</h1>
    <div class="title">{self._escape_html(data.title)}</div>
    <div class="contact-info">{contact_html}</div>
  </header>
  {summary_section}
  {work_section}
  {proj_section}
  {edu_section}
  {skills_section}
  {awards_section}
  {lang_section}
</body>
</html>"""


class ProfessionalTemplate(BaseTemplate):
    def render(self, data: ResumeData) -> str:
        contact_html = self._render_contact(data.contact)
        summary_html = f"<p>{self._escape_html(data.summary)}</p>" if data.summary else ""
        work_html = self._render_work_experience(data.work_experience)
        edu_html = self._render_education(data.education)
        proj_html = self._render_projects(data.projects)
        skills_html = self._render_skills(data.skills)
        awards_html = self._render_awards(data.awards)
        lang_html = self._render_languages(data.languages)

        work_section = f'<section><h2>工作经历</h2>{work_html}</section>' if work_html else ""
        edu_section = f'<section><h2>教育背景</h2>{edu_html}</section>' if edu_html else ""
        proj_section = f'<section><h2>项目经历</h2>{proj_html}</section>' if proj_html else ""
        skills_section = f'<section><h2>专业技能</h2>{skills_html}</section>' if skills_html else ""
        awards_section = f'<section><h2>荣誉奖项</h2>{awards_html}</section>' if awards_html else ""
        lang_section = f'<section><h2>语言能力</h2>{lang_html}</section>' if lang_html else ""
        summary_section = f'<section class="summary"><h2>职业概述</h2>{summary_html}</section>' if summary_html else ""

        return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<title>{self._escape_html(data.name)} - 简历</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: 'Georgia', 'SimSun', serif; font-size: 11pt; line-height: 1.7; color: #1a1a1a; max-width: 820px; margin: 0 auto; padding: 50px 60px; }}
  .header {{ text-align: center; margin-bottom: 30px; }}
  .header h1 {{ font-size: 26pt; letter-spacing: 2px; margin-bottom: 8px; }}
  .header .title {{ font-size: 13pt; color: #444; margin-bottom: 12px; font-style: italic; }}
  .contact-info {{ font-size: 10pt; color: #555; border-top: 1px solid #ddd; border-bottom: 1px solid #ddd; padding: 10px 0; }}
  .contact-item {{ margin: 0 10px; }}
  section {{ margin-bottom: 22px; }}
  h2 {{ font-size: 12pt; color: #1a1a1a; margin-bottom: 12px; text-transform: uppercase; letter-spacing: 1.5px; border-bottom: 1px solid #999; padding-bottom: 4px; }}
  h3 {{ font-size: 11.5pt; color: #1a1a1a; }}
  .work-item, .edu-item, .project-item {{ margin-bottom: 16px; }}
  .work-header, .edu-header, .project-header {{ display: flex; justify-content: space-between; align-items: baseline; }}
  .company, .degree, .role {{ color: #333; font-weight: bold; margin-bottom: 5px; }}
  .date {{ font-size: 10pt; color: #666; font-style: italic; }}
  ul {{ margin-left: 22px; margin-top: 6px; }}
  li {{ margin-bottom: 3px; }}
  .skill-category {{ margin-bottom: 6px; }}
  .award-item {{ margin-bottom: 10px; }}
  .award-header {{ display: flex; justify-content: space-between; }}
  .summary p {{ text-align: justify; text-indent: 2em; }}
  @media print {{ body {{ padding: 30px; }} }}
</style>
</head>
<body>
  <header class="header">
    <h1>{self._escape_html(data.name)}</h1>
    <div class="title">{self._escape_html(data.title)}</div>
    <div class="contact-info">{contact_html}</div>
  </header>
  {summary_section}
  {work_section}
  {proj_section}
  {edu_section}
  {skills_section}
  {awards_section}
  {lang_section}
</body>
</html>"""


class MinimalistTemplate(BaseTemplate):
    def render(self, data: ResumeData) -> str:
        contact_html = self._render_contact(data.contact)
        summary_html = f"<p>{self._escape_html(data.summary)}</p>" if data.summary else ""
        work_html = self._render_work_experience(data.work_experience)
        edu_html = self._render_education(data.education)
        proj_html = self._render_projects(data.projects)
        skills_html = self._render_skills(data.skills)
        awards_html = self._render_awards(data.awards)
        lang_html = self._render_languages(data.languages)

        work_section = f'<section><h2>Experience</h2>{work_html}</section>' if work_html else ""
        edu_section = f'<section><h2>Education</h2>{edu_html}</section>' if edu_html else ""
        proj_section = f'<section><h2>Projects</h2>{proj_html}</section>' if proj_html else ""
        skills_section = f'<section><h2>Skills</h2>{skills_html}</section>' if skills_html else ""
        awards_section = f'<section><h2>Awards</h2>{awards_html}</section>' if awards_html else ""
        lang_section = f'<section><h2>Languages</h2>{lang_html}</section>' if lang_html else ""
        summary_section = f'<section class="summary">{summary_html}</section>' if summary_html else ""

        return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<title>{self._escape_html(data.name)} - Resume</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: 'Helvetica Neue', Helvetica, Arial, 'PingFang SC', sans-serif; font-size: 11pt; line-height: 1.6; color: #111; max-width: 700px; margin: 0 auto; padding: 60px 40px; }}
  .header {{ margin-bottom: 40px; }}
  .header h1 {{ font-size: 30pt; font-weight: 300; letter-spacing: -0.5px; margin-bottom: 4px; }}
  .header .title {{ font-size: 13pt; color: #666; font-weight: 300; margin-bottom: 15px; }}
  .contact-info {{ font-size: 10pt; color: #888; }}
  .contact-item {{ display: block; margin-bottom: 3px; }}
  section {{ margin-bottom: 30px; }}
  h2 {{ font-size: 10pt; color: #999; margin-bottom: 12px; font-weight: 500; text-transform: uppercase; letter-spacing: 2px; }}
  h3 {{ font-size: 12pt; font-weight: 600; }}
  .work-item, .edu-item, .project-item {{ margin-bottom: 20px; }}
  .work-header, .edu-header, .project-header {{ display: flex; justify-content: space-between; align-items: baseline; }}
  .company, .degree, .role {{ color: #555; font-size: 11pt; margin-bottom: 6px; }}
  .date {{ font-size: 10pt; color: #aaa; }}
  ul {{ margin-left: 18px; margin-top: 8px; }}
  li {{ margin-bottom: 4px; color: #333; }}
  .skill-category {{ margin-bottom: 8px; color: #444; }}
  .skill-category strong {{ font-weight: 600; }}
  .award-item {{ margin-bottom: 10px; }}
  .award-header {{ display: flex; justify-content: space-between; }}
  .summary p {{ color: #333; }}
  @media print {{ body {{ padding: 40px 30px; }} }}
</style>
</head>
<body>
  <header class="header">
    <h1>{self._escape_html(data.name)}</h1>
    <div class="title">{self._escape_html(data.title)}</div>
    <div class="contact-info">{contact_html}</div>
  </header>
  {summary_section}
  {work_section}
  {proj_section}
  {edu_section}
  {skills_section}
  {awards_section}
  {lang_section}
</body>
</html>"""
