from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///db.sqlite3'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy()
db.init_app(app)

# 모델 정의
class Topic(db.Model):
    __tablename__ = "topics"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True)
    created_at = db.Column(db.DateTime, default=datetime.now)
    posts = db.relationship('Post', backref='topic', lazy=True)

class Post(db.Model):
    __tablename__ = "posts"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100))
    content = db.Column(db.Text)
    author = db.Column(db.String(30))
    created_at = db.Column(db.DateTime, default=datetime.now)
    topic_id = db.Column(db.Integer, db.ForeignKey('topics.id'), nullable=False)

# DB 초기화 및 시드 데이터
def seed_data():
    # 주제 생성
    # topics = [f"주제{i+1}" for i in range(7)] # 기존 테스트 주제
    realistic_topics = ["자유 게시판", "IT 기술 동향", "취미 공유", "스포츠 이야기", "여행 후기", "음식 레시피", "영화/드라마 리뷰"]
    for t_name in realistic_topics:
        if not Topic.query.filter_by(name=t_name).first():
            topic = Topic(name=t_name)
            db.session.add(topic)
    db.session.commit()

    # 각 주제에 게시글 2개씩 (내용 변경)
    topic_posts_data = {
        "자유 게시판": [("오늘 날씨 좋네요!", "간단하게 안부나눠요~", "김철수"), ("주말 계획 공유해요", "다들 주말에 뭐하시나요?", "박영희")],
        "IT 기술 동향": [("최신 AI 기술 뉴스", "GPT-5 기대됩니다.", "이민호"), ("클라우드 마이그레이션 경험 공유", "삽질 후기 남겨요", "최지영")],
        "취미 공유": [("요즘 즐겨하는 취미 있으신가요?", "저는 뜨개질에 빠졌어요", "한지훈"), ("등산 초보 질문있습니다", "어떤 준비물이 필요할까요?", "송혜교")],
        "스포츠 이야기": [("손흥민 오늘 경기 골 봤어요!", "역시 월클!", "유재석"), ("프로야구 시즌 시작", "응원팀 순위는?", "강호동")],
        "여행 후기": [("제주도 혼자 여행", "맛집 추천 받아요", "이지은"), ("파리 한 달 살기 후기", "혼자 가도 좋네요", "박보검")],
        "음식 레시피": [("간단한 저녁 메뉴 추천", "10분 완성 레시피!", "백종원"), ("김치찌개 맛있게 끓이는 법", "저만의 비법 공개", "김수미")],
        "영화/드라마 리뷰": [("최근 재밌게 본 넷플릭스", "추천 부탁드려요", "정우성"), ("인생 드라마 있어요?", "봐도봐도 안 질리는 드라마는?", "김태리")]
    }

    for topic in Topic.query.all():
        posts = Post.query.filter_by(topic_id=topic.id).all()
        existing_post_titles = [p.title for p in posts]
        
        if topic.name in topic_posts_data:
            for title, content, author in topic_posts_data[topic.name]:
                if title not in existing_post_titles:
                    post = Post(
                        title=title,
                        content=content,
                        author=author,
                        topic_id=topic.id
                    )
                    db.session.add(post)
                    # 각 주제당 최소 2개의 게시글을 유지하기 위해 여기서는 2개까지만 추가
                    if len(Post.query.filter_by(topic_id=topic.id).all()) >= 2:
                        break

    db.session.commit()

def init_db():
    with app.app_context():
        db.create_all()
        
        # 기존 테스트 주제 삭제
        old_topics = [f"주제{i+1}" for i in range(7)]
        for t_name in old_topics:
            topic_to_delete = Topic.query.filter_by(name=t_name).first()
            if topic_to_delete:
                # 해당 주제의 모든 게시글 먼저 삭제 (Foreign Key 제약 조건 때문에 필요)
                Post.query.filter_by(topic_id=topic_to_delete.id).delete()
                db.session.delete(topic_to_delete)
        db.session.commit()

        seed_data()

# 메인 페이지
@app.route("/")
def index():
    topics = Topic.query.all()
    # 게시글 수 기준 내림차순, 없으면 가나다순
    topics = sorted(topics, key=lambda t: (-len(t.posts), t.name))
    
    selected_topic_id = request.args.get("topic")
    selected_topic = None
    posts = []
    
    if selected_topic_id:
        selected_topic = Topic.query.get(int(selected_topic_id))
        if selected_topic:
            posts = Post.query.filter_by(topic_id=selected_topic.id).all()
    
    return render_template(
        "index.html",
        topics=topics,
        posts=posts,
        selected_topic=selected_topic
    )

@app.route("/write")
def write_post():
    topics = Topic.query.all()
    return render_template("write.html", topics=topics)

@app.route("/create_post", methods=["POST"])
def create_post():
    title = request.form['title']
    content = request.form['content']
    author = request.form['author']
    topic_id = request.form['topic_id']

    new_post = Post(
        title=title,
        content=content,
        author=author,
        topic_id=int(topic_id) # topic_id는 숫자로 변환해야 함
    )

    db.session.add(new_post)
    db.session.commit()

    return redirect(url_for('index', topic=topic_id))

if __name__ == "__main__":
    init_db()
    app.run(debug=True) 