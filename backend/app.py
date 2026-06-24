import os
import json
import uuid
from flask import Flask, request, jsonify, send_from_directory, Response
from flask_cors import CORS

from models import ResumeData, RESUME_JSON_SCHEMA
from template_engine import TemplateEngine
from exporter import Exporter
from ai_features import ContentPolisher, SummaryGenerator, SkillMatcher
from resume_analyzer import ResumeAnalyzer, JobSuggestionEngine
from version_manager import VersionManager, ShareManager
from interview_prep import InterviewPreparer, PortfolioManager

app = Flask(__name__, static_folder='static', static_url_path='/static')
CORS(app)

template_engine = TemplateEngine()
exporter = Exporter(template_engine)
content_polisher = ContentPolisher()
summary_generator = SummaryGenerator()
skill_matcher = SkillMatcher()
resume_analyzer = ResumeAnalyzer()
job_suggestion_engine = JobSuggestionEngine()
version_manager = VersionManager()
share_manager = ShareManager()
interview_preparer = InterviewPreparer()
portfolio_manager = PortfolioManager()

DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')
os.makedirs(DATA_DIR, exist_ok=True)


def _get_resume_path(resume_id: str) -> str:
    return os.path.join(DATA_DIR, f'{resume_id}.json')


def _save_resume(resume_id: str, data: dict):
    path = _get_resume_path(resume_id)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def _load_resume(resume_id: str) -> dict:
    path = _get_resume_path(resume_id)
    if not os.path.exists(path):
        return {}
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


@app.route('/')
def index():
    return send_from_directory('static', 'index.html')


@app.route('/api/templates', methods=['GET'])
def get_templates():
    templates = template_engine.get_template_list()
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': templates
    })


@app.route('/api/schema', methods=['GET'])
def get_schema():
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': RESUME_JSON_SCHEMA
    })


@app.route('/api/resume', methods=['POST'])
def create_resume():
    data = request.get_json() or {}
    resume_id = str(uuid.uuid4())[:8]
    data['user_id'] = resume_id
    resume = ResumeData.from_dict(data)
    _save_resume(resume_id, resume.to_dict())
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': {'resume_id': resume_id, **resume.to_dict()}
    })


@app.route('/api/resume/<resume_id>', methods=['GET'])
def get_resume(resume_id):
    data = _load_resume(resume_id)
    if not data:
        return jsonify({'code': 404, 'message': 'resume not found'}), 404
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': data
    })


@app.route('/api/resume/<resume_id>', methods=['PUT'])
def update_resume(resume_id):
    data = request.get_json() or {}
    existing = _load_resume(resume_id)
    if existing:
        existing.update(data)
        data = existing
    from datetime import datetime
    data['updated_at'] = datetime.now().isoformat()
    resume = ResumeData.from_dict(data)
    _save_resume(resume_id, resume.to_dict())
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': resume.to_dict()
    })


@app.route('/api/preview/<resume_id>', methods=['GET'])
def preview_resume(resume_id):
    template = request.args.get('template', 'classic')
    data = _load_resume(resume_id)
    if not data:
        return jsonify({'code': 404, 'message': 'resume not found'}), 404
    resume = ResumeData.from_dict(data)
    html = template_engine.render(resume, template)
    return Response(html, mimetype='text/html')


@app.route('/api/preview', methods=['POST'])
def preview_resume_post():
    template = request.args.get('template', 'classic')
    data = request.get_json() or {}
    resume = ResumeData.from_dict(data)
    html = template_engine.render(resume, template)
    return Response(html, mimetype='text/html')


@app.route('/api/export/txt/<resume_id>', methods=['GET'])
def export_txt(resume_id):
    data = _load_resume(resume_id)
    if not data:
        return jsonify({'code': 404, 'message': 'resume not found'}), 404
    resume = ResumeData.from_dict(data)
    txt = exporter.export_txt(resume)
    return Response(
        txt,
        mimetype='text/plain; charset=utf-8',
        headers={'Content-Disposition': f'attachment; filename="resume_{resume_id}.txt"'}
    )


@app.route('/api/export/txt', methods=['POST'])
def export_txt_post():
    data = request.get_json() or {}
    resume = ResumeData.from_dict(data)
    txt = exporter.export_txt(resume)
    return Response(
        txt,
        mimetype='text/plain; charset=utf-8',
        headers={'Content-Disposition': 'attachment; filename="resume.txt"'}
    )


@app.route('/api/export/html/<resume_id>', methods=['GET'])
def export_html(resume_id):
    template = request.args.get('template', 'classic')
    data = _load_resume(resume_id)
    if not data:
        return jsonify({'code': 404, 'message': 'resume not found'}), 404
    resume = ResumeData.from_dict(data)
    html = exporter.export_html(resume, template)
    return Response(
        html,
        mimetype='text/html; charset=utf-8',
        headers={'Content-Disposition': f'attachment; filename="resume_{resume_id}.html"'}
    )


@app.route('/api/export/pdf', methods=['POST'])
def export_pdf_post():
    template = request.args.get('template', 'classic')
    data = request.get_json() or {}
    resume = ResumeData.from_dict(data)
    
    pdf_bytes = exporter.export_pdf_with_fpdf(resume)
    if pdf_bytes is None:
        pdf_bytes = exporter.export_pdf_with_weasyprint(resume, template)
    if pdf_bytes is None:
        pdf_bytes = exporter.export_pdf_bytes(resume, template)
    
    if pdf_bytes is None:
        return jsonify({
            'code': 500,
            'message': 'PDF generation failed. Please check server environment.'
        }), 500
    
    return Response(
        pdf_bytes,
        mimetype='application/pdf',
        headers={'Content-Disposition': 'attachment; filename="resume.pdf"'}
    )


@app.route('/api/sample', methods=['GET'])
def get_sample_resume():
    sample = {
        "name": "张三",
        "title": "高级前端开发工程师",
        "summary": "5年前端开发经验，专注于React、Vue等现代前端框架，有大型SPA项目从0到1的搭建经验。热爱技术，善于解决复杂问题，具备良好的团队协作能力。",
        "contact": {
            "email": "zhangsan@example.com",
            "phone": "138-0000-0000",
            "linkedin": "linkedin.com/in/zhangsan",
            "github": "github.com/zhangsan",
            "website": "zhangsan.dev",
            "address": "北京市海淀区"
        },
        "work_experience": [
            {
                "id": "w1",
                "company": "某科技有限公司",
                "position": "高级前端开发工程师",
                "start_date": "2022-03",
                "end_date": "",
                "current": True,
                "description": "负责公司核心产品的前端架构设计与开发",
                "achievements": [
                    "主导重构公司主站，页面加载速度提升60%",
                    "搭建前端监控系统，线上问题发现效率提升80%",
                    "带领5人团队完成多个重点项目交付"
                ]
            },
            {
                "id": "w2",
                "company": "某互联网公司",
                "position": "前端开发工程师",
                "start_date": "2019-07",
                "end_date": "2022-02",
                "current": False,
                "description": "负责电商平台前端开发",
                "achievements": [
                    "独立开发商品详情页，日访问量超100万",
                    "优化首屏加载时间，FCP从3.5s降至1.2s",
                    "参与组件库建设，封装30+通用组件"
                ]
            }
        ],
        "projects": [
            {
                "id": "p1",
                "name": "企业级中后台管理系统",
                "role": "前端负责人",
                "start_date": "2023-01",
                "end_date": "2023-06",
                "description": "为企业客户定制的一站式管理平台",
                "achievements": [
                    "基于React18 + TypeScript搭建项目架构",
                    "封装权限路由、动态表单等核心模块",
                    "项目按期交付，客户满意度95%以上"
                ],
                "technologies": ["React", "TypeScript", "Ant Design", "Redux", "Webpack"],
                "link": ""
            }
        ],
        "education": [
            {
                "id": "e1",
                "school": "北京大学",
                "major": "计算机科学与技术",
                "degree": "本科",
                "start_date": "2015-09",
                "end_date": "2019-06",
                "description": "主修课程：数据结构、算法设计、操作系统、计算机网络等",
                "gpa": "3.8/4.0"
            }
        ],
        "skills": [
            {
                "category": "前端框架",
                "items": ["React", "Vue", "Next.js", "Nuxt.js"]
            },
            {
                "category": "编程语言",
                "items": ["JavaScript", "TypeScript", "Python", "Go"]
            },
            {
                "category": "工程化工具",
                "items": ["Webpack", "Vite", "Rollup", "ESLint", "Jest"]
            }
        ],
        "awards": [
            {
                "id": "a1",
                "name": "优秀员工",
                "issuer": "某科技有限公司",
                "date": "2023-12",
                "description": "年度优秀员工奖"
            }
        ],
        "languages": [
            {"name": "中文", "level": "母语"},
            {"name": "英语", "level": "流利（CET-6）"}
        ]
    }
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': sample
    })


@app.route('/api/ai/polish/description', methods=['POST'])
def ai_polish_description():
    data = request.get_json() or {}
    description = data.get('description', '')
    context = data.get('context', '')
    result = content_polisher.polish_description(description, context)
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': {'result': result}
    })


@app.route('/api/ai/polish/achievements', methods=['POST'])
def ai_polish_achievements():
    data = request.get_json() or {}
    achievements = data.get('achievements', [])
    context = data.get('context', '')
    result = content_polisher.polish_achievements(achievements, context)
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': {'result': result}
    })


@app.route('/api/ai/questions', methods=['POST'])
def ai_generate_questions():
    data = request.get_json() or {}
    description = data.get('description', '')
    questions = content_polisher.generate_questions(description)
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': {'questions': questions}
    })


@app.route('/api/ai/summary', methods=['POST'])
def ai_generate_summary():
    data = request.get_json() or {}
    target_position = data.get('target_position', '')
    resume_data = data.get('resume', {})
    resume = ResumeData.from_dict(resume_data)
    summary = summary_generator.generate(resume, target_position)
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': {'summary': summary}
    })


@app.route('/api/ai/skills/analyze', methods=['POST'])
def ai_analyze_skills():
    data = request.get_json() or {}
    jd_text = data.get('jd_text', '')
    user_skills = data.get('user_skills', [])
    resume_summary = data.get('resume_summary', '')
    result = skill_matcher.analyze(jd_text, user_skills, resume_summary)
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': result
    })


@app.route('/api/ai/keywords/inject', methods=['POST'])
def ai_inject_keywords():
    data = request.get_json() or {}
    description = data.get('description', '')
    keywords = data.get('keywords', [])
    result = content_polisher.inject_keywords(description, keywords)
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': {'result': result}
    })


@app.route('/api/suggest/positions', methods=['GET'])
def suggest_positions():
    keyword = request.args.get('keyword', '')
    limit = int(request.args.get('limit', 5))
    positions = job_suggestion_engine.suggest_positions(keyword, limit)
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': positions
    })


@app.route('/api/suggest/job-info', methods=['GET'])
def get_job_info():
    position = request.args.get('position', '')
    job = job_suggestion_engine.match_job(position)
    if not job:
        return jsonify({
            'code': 404,
            'message': 'position not found',
            'data': None
        })
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': job
    })


@app.route('/api/suggest/responsibilities', methods=['GET'])
def get_responsibilities():
    position = request.args.get('position', '')
    responsibilities = job_suggestion_engine.get_responsibilities(position)
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': responsibilities
    })


@app.route('/api/suggest/achievements-template', methods=['GET'])
def get_achievements_template():
    position = request.args.get('position', '')
    achievements = job_suggestion_engine.get_achievements_template(position)
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': achievements
    })


@app.route('/api/suggest/key-skills', methods=['GET'])
def get_key_skills():
    position = request.args.get('position', '')
    skills = job_suggestion_engine.get_key_skills(position)
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': skills
    })


@app.route('/api/analyze/resume', methods=['POST'])
def analyze_resume():
    data = request.get_json() or {}
    jd_text = data.get('jd_text', '')
    resume_data = data.get('resume', {})
    resume = ResumeData.from_dict(resume_data)
    result = resume_analyzer.analyze(resume, jd_text)
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': result
    })


@app.route('/api/versions/<resume_id>', methods=['GET'])
def list_versions(resume_id):
    versions = version_manager.list_versions(resume_id)
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': versions
    })


@app.route('/api/versions/<resume_id>', methods=['POST'])
def create_version(resume_id):
    data = request.get_json() or {}
    resume_data = data.get('resume', {})
    version_name = data.get('name', '')
    description = data.get('description', '')
    version = version_manager.create_version(resume_id, resume_data, version_name, description)
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': version
    })


@app.route('/api/versions/<resume_id>/<version_id>', methods=['GET'])
def get_version(resume_id, version_id):
    version = version_manager.get_version(resume_id, version_id)
    if not version:
        return jsonify({'code': 404, 'message': 'version not found'}), 404
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': version
    })


@app.route('/api/versions/<resume_id>/<version_id>', methods=['PUT'])
def update_version(resume_id, version_id):
    data = request.get_json() or {}
    name = data.get('name')
    description = data.get('description')
    version = version_manager.update_version(resume_id, version_id, name, description)
    if not version:
        return jsonify({'code': 404, 'message': 'version not found'}), 404
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': version
    })


@app.route('/api/versions/<resume_id>/<version_id>', methods=['DELETE'])
def delete_version(resume_id, version_id):
    result = version_manager.delete_version(resume_id, version_id)
    if not result:
        return jsonify({'code': 404, 'message': 'version not found'}), 404
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': {'deleted': True}
    })


@app.route('/api/versions/<resume_id>/<version_id>/restore', methods=['POST'])
def restore_version(resume_id, version_id):
    restored_data = version_manager.restore_version(resume_id, version_id)
    if not restored_data:
        return jsonify({'code': 404, 'message': 'version not found'}), 404
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': restored_data
    })


@app.route('/api/versions/<resume_id>/diff', methods=['GET'])
def diff_versions(resume_id):
    version_a = request.args.get('a', '')
    version_b = request.args.get('b', '')
    diff = version_manager.diff_versions(resume_id, version_a, version_b)
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': diff
    })


@app.route('/api/shares/<resume_id>', methods=['GET'])
def list_shares(resume_id):
    shares = share_manager.list_shares(resume_id)
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': shares
    })


@app.route('/api/shares/<resume_id>', methods=['POST'])
def create_share(resume_id):
    data = request.get_json() or {}
    resume_data = data.get('resume', {})
    template = data.get('template', 'classic')
    title = data.get('title', '')
    expire_days = int(data.get('expire_days', 30))
    share = share_manager.create_share(resume_id, resume_data, template, title, expire_days)
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': share
    })


@app.route('/api/shares/<share_token>', methods=['PUT'])
def update_share(share_token):
    data = request.get_json() or {}
    enabled = data.get('enabled')
    expire_days = data.get('expire_days')
    title = data.get('title')
    share = share_manager.update_share(share_token, enabled, expire_days, title)
    if not share:
        return jsonify({'code': 404, 'message': 'share not found'}), 404
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': share
    })


@app.route('/api/shares/<share_token>', methods=['DELETE'])
def delete_share(share_token):
    result = share_manager.delete_share(share_token)
    if not result:
        return jsonify({'code': 404, 'message': 'share not found'}), 404
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': {'deleted': True}
    })


@app.route('/share/<share_token>', methods=['GET'])
def view_share(share_token):
    share = share_manager.get_share(share_token)
    if not share:
        return 'Share link not found or expired', 404
    resume_data = share['data']
    template = share['meta'].get('template', 'classic')
    resume = ResumeData.from_dict(resume_data)
    html = template_engine.render(resume, template)
    return Response(html, mimetype='text/html')


@app.route('/api/interview/questions', methods=['POST'])
def generate_interview_questions():
    data = request.get_json() or {}
    resume_data = data.get('resume', {})
    target_position = data.get('target_position', '')
    question_types = data.get('question_types', ['behavioral', 'technical', 'situational'])
    count_per_type = int(data.get('count_per_type', 3))
    
    resume = ResumeData.from_dict(resume_data)
    result = interview_preparer.generate_interview_questions(
        resume, target_position, question_types, count_per_type
    )
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': result
    })


@app.route('/api/interview/star-response', methods=['POST'])
def generate_star_response():
    data = request.get_json() or {}
    resume_data = data.get('resume', {})
    question = data.get('question', '')
    experience_type = data.get('experience_type', 'work')
    
    resume = ResumeData.from_dict(resume_data)
    result = interview_preparer.generate_star_response(resume, question, experience_type)
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': result
    })


@app.route('/api/interview/mock-session', methods=['POST'])
def create_mock_interview():
    data = request.get_json() or {}
    resume_data = data.get('resume', {})
    target_position = data.get('target_position', '')
    num_questions = int(data.get('num_questions', 5))
    
    resume = ResumeData.from_dict(resume_data)
    result = interview_preparer.simulate_mock_interview(resume, target_position, num_questions)
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': result
    })


@app.route('/api/interview/evaluate', methods=['POST'])
def evaluate_interview_response():
    data = request.get_json() or {}
    question = data.get('question', '')
    response = data.get('response', '')
    question_type = data.get('question_type', 'behavioral')
    
    result = interview_preparer.evaluate_response(question, response, question_type)
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': result
    })


@app.route('/api/portfolio/suggest', methods=['POST'])
def suggest_portfolio_description():
    data = request.get_json() or {}
    project_name = data.get('project_name', '')
    role = data.get('role', '')
    technologies = data.get('technologies', [])
    achievements = data.get('achievements', [])
    
    result = portfolio_manager.suggest_portfolio_description(
        project_name, role, technologies, achievements
    )
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': result
    })


@app.route('/api/portfolio/validate', methods=['POST'])
def validate_portfolio_attachment():
    data = request.get_json() or {}
    file_type = data.get('file_type', '')
    file_size = int(data.get('file_size', 0))
    
    result = portfolio_manager.validate_attachment(file_type, file_size)
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': result
    })


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
