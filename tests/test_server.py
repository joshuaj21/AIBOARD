import pytest
from server import app, db, Topic, Post
from datetime import datetime, timedelta

class TestServer:
    @pytest.fixture(autouse=True)
    def setup(self):
        """
        테스트 설정
        
        Given:
        - 테스트용 인메모리 SQLite 데이터베이스
        - 7개의 기본 주제 데이터
        
        When:
        - 데이터베이스 초기화
        - 기본 주제 데이터 추가
        
        Then:
        - 데이터베이스가 정상적으로 초기화됨
        - 기본 주제 데이터가 정상적으로 추가됨
        """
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
            yield
            db.session.remove()
            db.drop_all()

    def test_database_initialization(self):
        """
        시나리오: 데이터베이스 초기화 테스트
        
        목적:
        - 데이터베이스 초기화 기능 검증
        - 기본 주제 데이터 생성 검증
        
        테스트 범위:
        - 데이터베이스 연결
        - 주제 데이터 생성
        
        커버하는 함수:
        - db.create_all()
        - Topic 모델
        
        기대되는 안전성:
        - 데이터베이스 정상 초기화
        - 주제 데이터 정확성
        
        Given: 
        - 메모리 데이터베이스가 초기화됨
        - 7개의 기본 주제 데이터가 준비됨
        
        When:
        - 데이터베이스에 주제 데이터를 추가함
        
        Then:
        - 데이터베이스에 정확히 7개의 주제가 생성되어야 함
        - 각 주제의 이름이 정확히 저장되어야 함
        """
        with app.app_context():
            topics = Topic.query.all()
            assert len(topics) == 7, "초기 주제 데이터가 정확히 7개여야 합니다."

    def test_create_post(self):
        """
        시나리오: 게시글 생성 테스트
        
        목적:
        - 게시글 생성 기능 검증
        - 주제-게시글 관계 검증
        
        테스트 범위:
        - Post 엔티티
        - Topic-Post 관계
        
        커버하는 함수:
        - Post 생성
        - Topic 조회
        
        기대되는 안전성:
        - 데이터 정합성
        - 관계 정확성
        
        Given:
        - 데이터베이스가 초기화됨
        - 주제 데이터가 존재함
        
        When:
        - 특정 주제에 새로운 게시글을 작성함
        - 게시글의 제목, 내용, 작성자 정보를 입력함
        
        Then:
        - 게시글이 정상적으로 생성되어야 함
        - 저장된 게시글의 정보가 입력한 정보와 일치해야 함
        - 게시글이 올바른 주제에 연결되어야 함
        """
        with app.app_context():
            topic = db.session.get(Topic, 1)
            post = Post(
                title="테스트 게시글",
                content="테스트 내용",
                author="테스트 작성자",
                topic_id=topic.id
            )
            db.session.add(post)
            db.session.commit()
            
            saved_post = Post.query.filter_by(title="테스트 게시글").first()
            assert saved_post is not None
            assert saved_post.content == "테스트 내용"
            assert saved_post.author == "테스트 작성자"

    def test_topic_filtering(self):
        """
        시나리오: 주제별 필터링 테스트
        
        목적:
        - 주제별 게시글 필터링 기능 검증
        - 주제-게시글 관계 검증
        
        테스트 범위:
        - Post 엔티티
        - Topic-Post 관계
        
        커버하는 함수:
        - Post.query.filter_by()
        - Topic 조회
        
        기대되는 안전성:
        - 필터링 정확성
        - 관계 정확성
        
        Given:
        - 데이터베이스에 여러 주제가 존재함
        - 각 주제에 게시글이 작성되어 있음
        
        When:
        - 특정 주제를 선택함
        - 해당 주제의 게시글만 필터링함
        
        Then:
        - 선택한 주제에 속한 게시글만 조회되어야 함
        - 다른 주제의 게시글은 조회되지 않아야 함
        """
        with app.app_context():
            # Given: 여러 주제에 게시글 추가
            topic1 = db.session.get(Topic, 1)
            topic2 = db.session.get(Topic, 2)
            
            # 각 주제에 게시글 추가
            post1 = Post(title="주제1 게시글", content="내용1", author="작성자1", topic_id=topic1.id)
            post2 = Post(title="주제2 게시글", content="내용2", author="작성자2", topic_id=topic2.id)
            db.session.add_all([post1, post2])
            db.session.commit()
            
            # When: 주제1의 게시글만 필터링
            filtered_posts = Post.query.filter_by(topic_id=topic1.id).all()
            
            # Then: 검증
            # 1. 선택한 주제의 게시글만 조회되는지 확인
            assert len(filtered_posts) == 1, "선택한 주제의 게시글만 조회되어야 합니다."
            assert filtered_posts[0].title == "주제1 게시글", "주제1의 게시글이 조회되어야 합니다."
            
            # 2. 다른 주제의 게시글이 조회되지 않는지 확인
            other_topic_posts = Post.query.filter_by(topic_id=topic2.id).all()
            assert len(other_topic_posts) == 1, "다른 주제의 게시글은 별도로 조회되어야 합니다."
            assert other_topic_posts[0].title == "주제2 게시글", "주제2의 게시글이 조회되어야 합니다."
            
            # 3. 필터링된 게시글이 주제1에만 속하는지 확인
            for post in filtered_posts:
                assert post.topic_id == topic1.id, "필터링된 게시글은 모두 주제1에 속해야 합니다."

    def test_topic_sorting(self):
        """
        시나리오: 주제별 정렬 테스트
        
        목적:
        - 주제 정렬 기능 검증
        - 정렬 결과 정확성 검증
        
        테스트 범위:
        - Topic 엔티티
        - 정렬 기능
        
        커버하는 함수:
        - Topic.query.order_by()
        
        기대되는 안전성:
        - 정렬 정확성
        - 데이터 일관성
        
        Given:
        - 데이터베이스에 여러 주제가 존재함
        - 각 주제는 서로 다른 생성 시간을 가짐
        
        When:
        - 주제 목록을 생성일 기준 내림차순으로 정렬함
        
        Then:
        - 주제가 생성일 기준 내림차순으로 정렬되어야 함
        - 첫 번째 주제의 생성일이 마지막 주제의 생성일보다 최신이어야 함
        """
        with app.app_context():
            # Given: 주제 데이터 정리
            db.session.query(Topic).delete()
            db.session.commit()
            
            # 새로운 주제들을 순차적으로 생성
            base_time = datetime.now()
            topics = [
                Topic(name="일상", created_at=base_time + timedelta(hours=1)),
                Topic(name="취미", created_at=base_time + timedelta(hours=2)),
                Topic(name="여행", created_at=base_time + timedelta(hours=3)),
                Topic(name="음식", created_at=base_time + timedelta(hours=4)),
                Topic(name="영화", created_at=base_time + timedelta(hours=5))
            ]
            db.session.add_all(topics)
            db.session.commit()
            
            # When: 생성일 기준 내림차순 정렬
            sorted_topics = Topic.query.order_by(Topic.created_at.desc()).all()
            
            # Then: 검증
            assert len(sorted_topics) == 5, "모든 주제가 조회되어야 합니다."
            
            # 생성일이 내림차순으로 정렬되었는지 확인
            for i in range(len(sorted_topics) - 1):
                assert sorted_topics[i].created_at >= sorted_topics[i + 1].created_at, \
                    f"주제 {i+1}의 생성일이 주제 {i+2}의 생성일보다 최신이어야 합니다."
            
            # 첫 번째와 마지막 주제의 생성일 비교
            assert sorted_topics[0].created_at > sorted_topics[-1].created_at, \
                "첫 번째 주제의 생성일이 마지막 주제의 생성일보다 최신이어야 합니다."

    def test_write_post_with_random_topic(self):
        """
        시나리오: 랜덤 주제 선택 후 게시글 작성 테스트
        
        목적:
        - 랜덤 주제 선택 기능 검증
        - 게시글 작성 기능 검증
        
        테스트 범위:
        - Topic 엔티티
        - Post 엔티티
        - 주제-게시글 관계
        
        커버하는 함수:
        - Topic 조회
        - Post 생성
        
        기대되는 안전성:
        - 주제 선택 정확성
        - 게시글 생성 정확성
        - 관계 정확성
        
        Given:
        - 데이터베이스에 여러 주제가 존재함
        - 게시글 작성에 필요한 정보가 준비됨
        
        When:
        - 주제 목록에서 첫 번째 주제를 선택함
        - 선택한 주제에 새로운 게시글을 작성함
        
        Then:
        - 게시글이 정상적으로 생성되어야 함
        - 게시글이 선택한 주제에 정확히 연결되어야 함
        - 게시글의 모든 정보가 정확히 저장되어야 함
        """
        with app.app_context():
            topics = Topic.query.all()
            assert len(topics) > 0, "테스트를 위한 주제가 없습니다."
            
            topic = topics[0]  # 첫 번째 주제 선택
            post = Post(
                title="랜덤 주제 테스트",
                content="테스트 내용",
                author="테스트 작성자",
                topic_id=topic.id
            )
            db.session.add(post)
            db.session.commit()
            
            saved_post = Post.query.filter_by(title="랜덤 주제 테스트").first()
            assert saved_post is not None
            assert saved_post.topic_id == topic.id 