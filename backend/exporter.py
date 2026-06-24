import io
from typing import Optional
from models import ResumeData
from template_engine import TemplateEngine


class Exporter:
    def __init__(self, template_engine: TemplateEngine):
        self.template_engine = template_engine

    def export_txt(self, resume_data: ResumeData) -> str:
        lines = []

        lines.append(resume_data.name)
        if resume_data.title:
            lines.append(resume_data.title)
        lines.append("=" * 50)

        contact = resume_data.contact
        contact_parts = []
        if contact.email:
            contact_parts.append(f"邮箱: {contact.email}")
        if contact.phone:
            contact_parts.append(f"电话: {contact.phone}")
        if contact.linkedin:
            contact_parts.append(f"LinkedIn: {contact.linkedin}")
        if contact.github:
            contact_parts.append(f"GitHub: {contact.github}")
        if contact.website:
            contact_parts.append(f"网站: {contact.website}")
        if contact.address:
            contact_parts.append(f"地址: {contact.address}")
        if contact_parts:
            lines.extend(contact_parts)
        lines.append("")

        if resume_data.summary:
            lines.append("个人简介")
            lines.append("-" * 30)
            lines.append(resume_data.summary)
            lines.append("")

        if resume_data.work_experience:
            lines.append("工作经历")
            lines.append("-" * 30)
            for work in resume_data.work_experience:
                end_date = "至今" if work.current else work.end_date
                lines.append(f"{work.position} | {work.company}")
                lines.append(f"{work.start_date} - {end_date}")
                if work.description:
                    lines.append(work.description)
                if work.achievements:
                    for ach in work.achievements:
                        lines.append(f"  - {ach}")
                lines.append("")

        if resume_data.projects:
            lines.append("项目经历")
            lines.append("-" * 30)
            for proj in resume_data.projects:
                lines.append(f"{proj.name} | {proj.role}")
                lines.append(f"{proj.start_date} - {proj.end_date}")
                if proj.description:
                    lines.append(proj.description)
                if proj.achievements:
                    for ach in proj.achievements:
                        lines.append(f"  - {ach}")
                if proj.technologies:
                    lines.append(f"技术栈: {', '.join(proj.technologies)}")
                if proj.link:
                    lines.append(f"链接: {proj.link}")
                lines.append("")

        if resume_data.education:
            lines.append("教育背景")
            lines.append("-" * 30)
            for edu in resume_data.education:
                gpa = f" | GPA: {edu.gpa}" if edu.gpa else ""
                lines.append(f"{edu.school}")
                lines.append(f"{edu.degree} - {edu.major}{gpa}")
                lines.append(f"{edu.start_date} - {edu.end_date}")
                if edu.description:
                    lines.append(edu.description)
                lines.append("")

        if resume_data.skills:
            lines.append("技能")
            lines.append("-" * 30)
            for skill in resume_data.skills:
                lines.append(f"{skill.category}: {', '.join(skill.items)}")
            lines.append("")

        if resume_data.awards:
            lines.append("奖项证书")
            lines.append("-" * 30)
            for award in resume_data.awards:
                lines.append(f"{award.name} | {award.issuer} | {award.date}")
                if award.description:
                    lines.append(award.description)
            lines.append("")

        if resume_data.languages:
            lines.append("语言能力")
            lines.append("-" * 30)
            for lang in resume_data.languages:
                lines.append(f"{lang.name} - {lang.level}")
            lines.append("")

        return "\n".join(lines)

    def export_html(self, resume_data: ResumeData, template_name: str = "classic") -> str:
        return self.template_engine.render(resume_data, template_name)

    def export_pdf_bytes(self, resume_data: ResumeData, template_name: str = "classic") -> Optional[bytes]:
        try:
            import pdfkit
            html = self.export_html(resume_data, template_name)
            options = {
                'encoding': 'UTF-8',
                'page-size': 'A4',
                'margin-top': '0mm',
                'margin-right': '0mm',
                'margin-bottom': '0mm',
                'margin-left': '0mm',
                'no-outline': None,
                'enable-local-file-access': None,
            }
            pdf_bytes = pdfkit.from_string(html, False, options=options)
            return pdf_bytes
        except ImportError:
            return None

    def export_pdf_with_weasyprint(self, resume_data: ResumeData, template_name: str = "classic") -> Optional[bytes]:
        try:
            from weasyprint import HTML
            html = self.export_html(resume_data, template_name)
            pdf_bytes = HTML(string=html).write_pdf()
            return pdf_bytes
        except Exception:
            return None

    def export_pdf_with_fpdf(self, resume_data: ResumeData) -> Optional[bytes]:
        try:
            from fpdf import FPDF
            import os
            
            pdf = FPDF()
            pdf.set_auto_page_break(auto=True, margin=15)
            pdf.add_page()
            
            font_path = r"C:\Windows\Fonts\simhei.ttf"
            if not os.path.exists(font_path):
                font_path = r"C:\Windows\Fonts\simsun.ttc"
            if not os.path.exists(font_path):
                return None
            
            pdf.add_font("zh", "", font_path)
            pdf.add_font("zh", "B", font_path)
            
            left_margin = 15
            pdf.set_left_margin(left_margin)
            pdf.set_right_margin(15)
            
            page_width = 210 - 30
            
            pdf.set_font("zh", "B", 18)
            pdf.cell(0, 10, txt=resume_data.name or "Resume", ln=True, align="C")
            
            if resume_data.title:
                pdf.set_font("zh", "", 12)
                pdf.cell(0, 8, txt=resume_data.title, ln=True, align="C")
            
            contact_parts = []
            c = resume_data.contact
            if c.email:
                contact_parts.append(c.email)
            if c.phone:
                contact_parts.append(c.phone)
            if c.linkedin:
                contact_parts.append(c.linkedin)
            if c.github:
                contact_parts.append(c.github)
            if c.address:
                contact_parts.append(c.address)
            
            if contact_parts:
                pdf.set_font("zh", "", 9)
                pdf.cell(0, 6, txt=" | ".join(contact_parts), ln=True, align="C")
            
            pdf.ln(4)
            
            def add_section(title):
                pdf.set_font("zh", "B", 12)
                pdf.set_fill_color(240, 240, 240)
                pdf.cell(0, 8, txt=title, ln=True, fill=True)
                pdf.ln(2)
            
            if resume_data.summary:
                add_section("Summary / 个人简介")
                pdf.set_font("zh", "", 10)
                pdf.multi_cell(0, 6, txt=resume_data.summary)
                pdf.ln(3)
            
            if resume_data.work_experience:
                add_section("Work Experience / 工作经历")
                for w in resume_data.work_experience:
                    pdf.set_font("zh", "B", 11)
                    pdf.cell(page_width * 0.6, 7, txt=w.company or "")
                    pdf.set_font("zh", "", 10)
                    end_date = "Present / 至今" if w.current else (w.end_date or "")
                    date_str = f"{w.start_date or ''} - {end_date}"
                    pdf.cell(page_width * 0.4, 7, txt=date_str, align="R", ln=True)
                    
                    pdf.set_font("zh", "", 10)
                    pdf.cell(0, 6, txt=w.position or "", ln=True)
                    
                    if w.description:
                        pdf.set_font("zh", "", 9)
                        pdf.multi_cell(0, 5, txt=w.description)
                    
                    if w.achievements:
                        pdf.set_font("zh", "", 9)
                        for ach in w.achievements:
                            if ach:
                                pdf.cell(4)
                                pdf.multi_cell(page_width - 4, 5, txt="• " + ach)
                    pdf.ln(3)
            
            if resume_data.projects:
                add_section("Projects / 项目经历")
                for p in resume_data.projects:
                    pdf.set_font("zh", "B", 11)
                    pdf.cell(page_width * 0.6, 7, txt=p.name or "")
                    pdf.set_font("zh", "", 10)
                    date_str = f"{p.start_date or ''} - {p.end_date or ''}"
                    pdf.cell(page_width * 0.4, 7, txt=date_str, align="R", ln=True)
                    
                    if p.role:
                        pdf.set_font("zh", "", 10)
                        pdf.cell(0, 6, txt=p.role, ln=True)
                    
                    if p.description:
                        pdf.set_font("zh", "", 9)
                        pdf.multi_cell(0, 5, txt=p.description)
                    
                    if p.achievements:
                        pdf.set_font("zh", "", 9)
                        for ach in p.achievements:
                            if ach:
                                pdf.cell(4)
                                pdf.multi_cell(page_width - 4, 5, txt="• " + ach)
                    
                    if p.technologies:
                        pdf.set_font("zh", "", 9)
                        pdf.cell(0, 5, txt="Tech: " + ", ".join(p.technologies), ln=True)
                    pdf.ln(3)
            
            if resume_data.education:
                add_section("Education / 教育背景")
                for e in resume_data.education:
                    pdf.set_font("zh", "B", 11)
                    pdf.cell(page_width * 0.6, 7, txt=e.school or "")
                    pdf.set_font("zh", "", 10)
                    date_str = f"{e.start_date or ''} - {e.end_date or ''}"
                    pdf.cell(page_width * 0.4, 7, txt=date_str, align="R", ln=True)
                    
                    pdf.set_font("zh", "", 10)
                    degree_major = ""
                    if e.degree:
                        degree_major += e.degree
                    if e.major:
                        degree_major += " - " + e.major
                    if e.gpa:
                        degree_major += f" | GPA: {e.gpa}"
                    if degree_major:
                        pdf.cell(0, 6, txt=degree_major, ln=True)
                    
                    if e.description:
                        pdf.set_font("zh", "", 9)
                        pdf.multi_cell(0, 5, txt=e.description)
                    pdf.ln(2)
            
            if resume_data.skills:
                add_section("Skills / 技能")
                pdf.set_font("zh", "", 10)
                for s in resume_data.skills:
                    pdf.set_font("zh", "B", 10)
                    pdf.cell(30, 6, txt=(s.category or "") + ":")
                    pdf.set_font("zh", "", 10)
                    pdf.multi_cell(page_width - 30, 6, txt=", ".join(s.items) if s.items else "")
                pdf.ln(2)
            
            if resume_data.awards:
                add_section("Awards / 奖项证书")
                for a in resume_data.awards:
                    pdf.set_font("zh", "B", 10)
                    pdf.cell(page_width * 0.6, 6, txt=a.name or "")
                    pdf.set_font("zh", "", 10)
                    pdf.cell(page_width * 0.4, 6, txt=a.date or "", align="R", ln=True)
                    if a.issuer:
                        pdf.set_font("zh", "", 9)
                        pdf.cell(0, 5, txt=a.issuer, ln=True)
                    if a.description:
                        pdf.set_font("zh", "", 9)
                        pdf.multi_cell(0, 5, txt=a.description)
                    pdf.ln(1)
            
            if resume_data.languages:
                add_section("Languages / 语言能力")
                pdf.set_font("zh", "", 10)
                for l in resume_data.languages:
                    pdf.cell(0, 6, txt=f"{l.name or ''} - {l.level or ''}", ln=True)
            
            return bytes(pdf.output())
        except Exception:
            return None
