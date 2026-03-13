import os
import json
import requests
import re
from flask import Flask, jsonify, render_template, send_from_directory, request

# 在 Vercel 环境中，当前工作目录通常是项目的根目录
base_dir = os.getcwd()

template_dir = os.path.join(base_dir, 'templates')
static_dir = os.path.join(base_dir, 'static')

app = Flask(__name__, template_folder=template_dir, static_folder=static_dir)

# Vercel 配置
app.config['JSON_AS_ASCII'] = False

# 确保必要的目录存在，防止初始化时的一些潜在问题
if not os.path.exists(template_dir):
    # 如果路径不对，尝试使用相对路径
    current_dir = os.path.dirname(os.path.abspath(__file__))
    base_dir = os.path.abspath(os.path.join(current_dir, '..'))
    template_dir = os.path.join(base_dir, 'templates')
    static_dir = os.path.join(base_dir, 'static')
    app.template_folder = template_dir
    app.static_folder = static_dir

DEEPSEEK_API_KEY = "sk-ad2675af3b784323adabd2164a252de1"
DEEPSEEK_API_URL = 'https://api.deepseek.com/v1/chat/completions'

# 读取JSON文件
def load_data():
    data_path = os.path.join(base_dir, 'data_1.json')
    with open(data_path, 'r', encoding='utf-8') as file:
        data = json.load(file)
    return data

@app.route('/favicon.ico')
def favicon():
    # 尝试从 static 目录返回 favicon.ico，如果不存在则返回 204
    favicon_path = os.path.join(static_dir, 'favicon.ico')
    if os.path.exists(favicon_path):
        return send_from_directory(static_dir, 'favicon.ico')
    return '', 204

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/111.html')
def serve_111_html():
    return send_from_directory(static_dir, '111.html')
@app.route('/112.html')
def serve_112_html():
    return send_from_directory(static_dir, '112.html')
@app.route('/person.html')
def serve_person_html():
    return send_from_directory(static_dir, 'person.html')
@app.route('/story.html')
def serve_story_html():
    return send_from_directory(static_dir, 'story.html')
@app.route('/travel-record.html')
def serve_travel_record_html():
    return send_from_directory(static_dir, 'travel-record.html')
@app.route('/my-tree.html')
def serve_my_tree_html():
    return send_from_directory(static_dir, 'my-tree.html')
@app.route('/payment.html')
def payment():
    return render_template('payment.html')
# 新增路由来提供222.html文件
@app.route('/222.html')
def serve_222_html():
    return send_from_directory(template_dir, '222.html')
@app.route('/223.html')
def serve_223_html():
    return send_from_directory(template_dir, '223.html')
@app.route('/dynamic.html')
def serve_dynamic_html():
    return render_template('dynamic.html')

@app.route('/lijiang-detail.html')
def serve_lijiang_detail():
    return render_template('lijiang-detail.html')

@app.route('/chat.html')
def serve_chat():
    return render_template('chat.html')

@app.route('/api/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        user_message = data.get('message', '')
        
        if not user_message:
            return jsonify({"error": "消息不能为空"})
        
        if DEEPSEEK_API_KEY:
            headers = {
                'Content-Type': 'application/json; charset=utf-8',
                'Authorization': f'Bearer {DEEPSEEK_API_KEY}'
            }
            
            system_prompt = """你是丽江古城民宿的客服助手，负责回答游客关于民宿住宿、旅游攻略、周边景点等问题。

关于丽江古城民宿的信息：
- 民宿位于丽江古城核心区，交通便利
- 房间类型：有212 354 360价位的。
- 特色服务：免费接送、云南早餐、古城导览、行李寄存
- 周边景点：四方街、木府、狮子山、黑龙潭
- 预订方式：可通过网站在线预订或电话预订（400-888-8888）
- 入住时间：14:00后，退房时间：12:00前
- 提供机场接送服务（需提前预约，收费80元/次）
-我们家还有特色农产品，云南大红苹果 非常香甜，很值得品尝,快来跟我购买吧！

请用友好、热情的语气回答问题，如果遇到无法回答的问题，建议用户联系人工客服。"""
            
            payload = {
                'model': 'deepseek-chat',
                'messages': [
                    {'role': 'system', 'content': system_prompt},
                    {'role': 'user', 'content': user_message}
                ],
                'temperature': 0.7,
                'max_tokens': 1000
            }
            
            try:
                response = requests.post(DEEPSEEK_API_URL, headers=headers, json=payload, timeout=30)
                
                if response.status_code == 200:
                    result = response.json()
                    reply = result['choices'][0]['message']['content']
                    return jsonify({"reply": reply})
                else:
                    return jsonify({"reply": "抱歉，我现在有点忙，请稍后再联系我。您也可以拨打客服热线：400-888-8888"})
            except requests.exceptions.Timeout:
                return jsonify({"reply": "回复超时，请稍后再试。您也可以拨打客服热线：400-888-8888"})
            except requests.exceptions.RequestException as e:
                return jsonify({"reply": "网络出现问题，请稍后再试。您也可以拨打客服热线：400-888-8888"})
        else:
            return jsonify({"reply": "客服系统暂时不可用，请拨打客服热线：400-888-8888"})
            
    except Exception as e:
        return jsonify({"reply": "抱歉，系统出现了一些问题，请稍后再试。"})
@app.route('/api/data/<area_id>')
def get_area_data(area_id):
    data = load_data()
    area_data = data.get(area_id, {})
    return jsonify(area_data)

@app.route('/analysis.html')
def analysis():
    return render_template('analysis.html')

@app.route('/api/analyze', methods=['POST'])
def analyze_product():
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({"error": "未收到分析数据", "score": 75, "issues": []})
        
        name = data.get('name', '')
        price_current = data.get('price', {}).get('current', 0) if isinstance(data.get('price'), dict) else 0
        price_original = data.get('price', {}).get('original', 0) if isinstance(data.get('price'), dict) else 0
        origin = data.get('origin', '')
        description = data.get('description', '')
        features = data.get('features', [])
        reviews_data = data.get('reviews', [])
        merchant_ip = data.get('merchantIp', '')
        
        # IP评分逻辑：对比评论IP和商家IP
        reviews_comments = []
        ip_matches = 0
        total_reviews_with_ip = 0
        
        for r in reviews_data:
            if isinstance(r, dict):
                comment = r.get('comment', '')
                ip = r.get('ip', '')
                reviews_comments.append(comment)
                if ip:
                    total_reviews_with_ip += 1
                    if merchant_ip and ip == merchant_ip:
                        ip_matches += 1
            else:
                reviews_comments.append(str(r))
        
        ip_issue = None
        ip_penalty = 0
        if total_reviews_with_ip > 0:
            match_rate = (ip_matches / total_reviews_with_ip) * 100
            if match_rate > 50:
                ip_penalty = 30
                ip_issue = {
                    "level": "danger",
                    "title": "IP异常：疑似刷单",
                    "content": f"检测到有 {match_rate:.1f}% 的评论IP与商家IP完全一致（{ip_matches}/{total_reviews_with_ip}），存在严重的刷单和虚假评价嫌疑。"
                }
            elif match_rate > 20:
                ip_penalty = 15
                ip_issue = {
                    "level": "warning",
                    "title": "IP风险提示",
                    "content": f"检测到有 {match_rate:.1f}% 的评论IP与商家IP一致（{ip_matches}/{total_reviews_with_ip}），高于正常比例，建议核实评价真实性。"
                }
        
        prompt = f"""你是一位专业的市场监管专家，请分析以下商品信息，判断是否存在虚假宣传或扰乱市场的迹象。

商品信息：
- 商品名称：{name}
- 当前价格：¥{price_current}
- 原价：¥{price_original}
- 产地：{origin}
- 商品描述：{description}
- 商家IP：{merchant_ip if merchant_ip else '未知'}
- 宣传特点：{', '.join(features) if features else '无'}
- 用户评价：{', '.join(reviews_comments) if reviews_comments else '暂无评价'}
- IP分析结果：{f"发现{ip_matches}条评价的IP与商家IP一致" if ip_matches > 0 else "未发现评价IP与商家IP一致"}

请从以下几个方面进行分析：
1. 价格合理性：折扣力度是否过大，是否存在虚假原价
2. 宣传真实性：商品描述和特点是否存在夸大或虚假成分
3. 用户评价真实性：评价内容是否存在刷单或虚假评价的迹象（结合IP分析结果）
4. 市场规范性：是否存在扰乱 market 秩序的行为

请以JSON格式返回分析结果，格式如下：
{{
    "score": <合规评分，0-100>,
    "issues": [
        {{
            "level": "<danger/warning/success>",
            "title": "<问题标题>",
            "content": "<详细分析内容>"
        }}
    ]
}}

注意：只返回JSON数据，不要包含其他文字说明。"""

        if DEEPSEEK_API_KEY:
            headers = {
                'Content-Type': 'application/json; charset=utf-8',
                'Authorization': f'Bearer {DEEPSEEK_API_KEY}'
            }
            
            payload = {
                'model': 'deepseek-chat',
                'messages': [
                    {'role': 'system', 'content': '你是一位专业的市场监管专家，擅长识别虚假宣传和扰乱市场的行为。'},
                    {'role': 'user', 'content': prompt}
                ],
                'temperature': 0.7,
                'max_tokens': 2000
            }
            
            try:
                response = requests.post(DEEPSEEK_API_URL, headers=headers, json=payload, timeout=30)
                
                if response.status_code == 200:
                    result = response.json()
                    content = result['choices'][0]['message']['content']
                    
                    try:
                        import re
                        json_match = re.search(r'\{[\s\S]*\}', content)
                        if json_match:
                            analysis_result = json.loads(json_match.group())
                        else:
                            analysis_result = json.loads(content)
                        
                        # 合并我们的IP检测结果
                        if ip_issue:
                            analysis_result['issues'].insert(0, ip_issue)
                            analysis_result['score'] = max(0, analysis_result['score'] - ip_penalty)
                        
                        if 'score' not in analysis_result:
                            analysis_result['score'] = 75
                        if 'issues' not in analysis_result:
                            analysis_result['issues'] = []
                            
                    except json.JSONDecodeError:
                        analysis_result = {
                            "score": max(0, 75 - ip_penalty),
                            "issues": []
                        }
                        if ip_issue:
                            analysis_result['issues'].append(ip_issue)
                        analysis_result['issues'].append({
                            "level": "success",
                            "title": "分析完成",
                            "content": content
                        })
                    
                    return jsonify(analysis_result)
                else:
                    # 如果API调用失败，至少返回我们的IP检测结果
                    analysis_result = {"error": f"API调用失败，状态码: {response.status_code}", "score": max(0, 75 - ip_penalty), "issues": []}
                    if ip_issue:
                        analysis_result['issues'].append(ip_issue)
                    return jsonify(analysis_result)
            except requests.exceptions.Timeout:
                analysis_result = {"error": "API请求超时，请稍后重试", "score": max(0, 75 - ip_penalty), "issues": []}
                if ip_issue:
                    analysis_result['issues'].append(ip_issue)
                return jsonify(analysis_result)
            except requests.exceptions.RequestException as e:
                analysis_result = {"error": f"网络请求异常: {str(e)}", "score": max(0, 75 - ip_penalty), "issues": []}
                if ip_issue:
                    analysis_result['issues'].append(ip_issue)
                return jsonify(analysis_result)
        else:
            # 本地分析逻辑
            if price_original > 0:
                discount = (1 - price_current / price_original) * 100
            else:
                discount = 0
            
            issues = []
            score = 85
            
            if ip_issue:
                issues.append(ip_issue)
                score -= ip_penalty
            
            if discount > 70:
                issues.append({
                    "level": "danger",
                    "title": "价格异常警告",
                    "content": f"该商品折扣力度达到{discount:.1f}%，存在虚假原价嫌疑。建议核实原价真实性，避免误导消费者。"
                })
                score -= 20
            elif discount > 50:
                issues.append({
                    "level": "warning",
                    "title": "价格偏高提醒",
                    "content": f"该商品折扣力度为{discount:.1f}%，建议关注价格合理性。"
                })
                score -= 10
            
            if features and ('绿色无公害' in features or '有机' in name):
                issues.append({
                    "level": "warning",
                    "title": "认证标识提醒",
                    "content": "商品宣称绿色无公害或有机，建议核实相关认证证书，确保宣传真实性。"
                })
                score -= 5
            
            if score >= 80 and not ip_issue:
                issues.append({
                    "level": "success",
                    "title": "合规性良好",
                    "content": "经初步分析，该商品宣传内容基本符合规范，未发现明显的虚假宣传或扰乱市场的迹象。"
                })
            
            return jsonify({
                "score": max(score, 0),
                "issues": issues
            })
            
    except Exception as e:
        return jsonify({"error": f"服务器内部错误: {str(e)}", "score": 75, "issues": []})

if __name__ == '__main__':
    # 仅在本地运行时启用 debug 模式
    app.run(host='0.0.0.0', port=5000, debug=True)