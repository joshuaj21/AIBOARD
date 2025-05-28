import pytest
import sys
import os
from datetime import datetime

def run_tests(test_files=None):
    """테스트 실행 함수"""
    # 테스트 결과 저장 디렉토리 생성
    result_dir = "test_result"
    if not os.path.exists(result_dir):
        os.makedirs(result_dir)
    
    # 테스트 결과 파일명 생성
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    result_file = os.path.join(result_dir, f"test_result_{timestamp}.txt")
    
    # 테스트 실행 옵션 설정
    pytest_args = [
        "-v",  # 상세 출력
        "--tb=short",  # 간단한 에러 트레이스백
        f"--junitxml={result_file}",  # JUnit XML 형식으로 결과 저장
    ]
    
    # 특정 테스트 파일이 지정된 경우
    if test_files:
        pytest_args.extend(test_files)
    else:
        # 모든 테스트 실행
        pytest_args.append("tests/")
    
    # 테스트 실행
    return pytest.main(pytest_args)

if __name__ == "__main__":
    # 커맨드 라인 인자로 테스트 파일을 받음
    test_files = sys.argv[1:] if len(sys.argv) > 1 else None
    exit_code = run_tests(test_files)
    sys.exit(exit_code) 