import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
import pytest
import random
from datetime import datetime
from server import app, db, Topic, Post

@pytest.fixture
def test_db():
    """테스트용 데이터베이스 설정"""
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    app.config['TESTING'] = True
    with app.app_context():
        db.create_all()
        # 초기 주제 데이터 추가
        topics = [
            Topic(name="일상"),
            Topic(name="취미"),
            Topic(name="여행"),
            Topic(name="음식"),
            Topic(name="영화"),
            Topic(name="음악"),
            Topic(name="게임")
        ]
        db.session.add_all(topics)
        db.session.commit()
        yield db
        db.session.remove()
        db.drop_all()

@pytest.fixture
def test_client():
    """테스트용 클라이언트 설정"""
    app.config['TESTING'] = True
    return app.test_client()

def test_write_post_with_random_topic(test_db, test_client):
    """
    시나리오: 랜덤 주제 선택 후 게시글 작성 테스트
    
    목적: 
    - 게시글 작성 기능의 정상 동작 여부 확인
    - 주제별 게시글 수 증가 확인
    
    테스트 범위:
    - Topic 엔티티
    - Post 엔티티
    - 게시글 작성 로직
    
    커버하는 함수:
    - Post 생성
    - Topic 조회
    - 게시글 수 계산
    
    기대되는 안전성:
    - 데이터 정합성
    - 게시글 수 정확성
    - 주제-게시글 관계 정확성
    """
    with app.app_context():
        # 1. Given: 초기 데이터 설정
        topics = Topic.query.all()
        assert len(topics) > 0, "테스트를 위한 주제가 없습니다."
        
        # 2. When: 랜덤 주제 선택 및 게시글 작성
        selected_topic = random.choice(topics)
        initial_post_count = len(selected_topic.posts)
        
        new_post = Post(
            title=f"테스트 게시글 {datetime.now()}",
            content="테스트 내용입니다.",
            author="테스트 작성자",
            topic_id=selected_topic.id
        )
        db.session.add(new_post)
        db.session.commit()
        
        # 3. Then: 결과 검증
        # 3.1 게시글 수 증가 확인
        updated_topic = db.session.get(Topic, selected_topic.id)
        final_post_count = len(updated_topic.posts)
        assert final_post_count == initial_post_count + 1, \
            f"게시글 수가 예상대로 증가하지 않았습니다. (초기: {initial_post_count}, 최종: {final_post_count})"
        
        # 3.2 작성된 게시글 정보 확인
        saved_post = Post.query.filter_by(title=new_post.title).first()
        assert saved_post is not None, "작성된 게시글을 찾을 수 없습니다."
        assert saved_post.topic_id == selected_topic.id, "게시글이 선택된 주제에 속하지 않습니다."
        assert saved_post.author == "테스트 작성자", "작성자 정보가 일치하지 않습니다." 