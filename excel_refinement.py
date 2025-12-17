import json
import pandas as pd
from pathlib import Path

def create_category_excel(json_file_path, output_file):
    """
    엔티티가 추출된 JSON 파일을 읽어서 '카테고리' 카테고리 엑셀 파일 생성
    
    Args:
        json_file_path (str): JSON 파일 경로
        output_file (str): 결과 엑셀 파일 경로
    """
    # JSON 파일 읽기
    with open(json_file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # 특정 카테고리 데이터 수집
    items = []
    
    # 각 텍스트에서 엔티티 추출
    for item in data:
        text = item.get('text', '')[:100] + '...'  # 원문은 앞부분 100자만 저장
        entities = item.get('entities', {}).get('YOUR_CATEGORY', [])
        
        for entity in entities:
            items.append({
                '엔티티': entity,
                '원문 일부': text
            })
    
    if not items:
        print("추출된 음료 엔티티가 없습니다.")
        return
        
    # DataFrame 생성
    df = pd.DataFrame(items)
    
    # 엔티티 기준으로 중복 제거
    df = df.drop_duplicates(subset=['엔티티'])
    
    # 엔티티 기준으로 정렬
    df = df.sort_values('엔티티')
    
    # 인덱스 1부터 시작하도록 설정
    df.index = range(1, len(df) + 1)
    
    # CSV 파일로 저장
    df.to_csv(output_file, encoding='utf-8-sig')
    print(f"'카테고리' CSV 파일 생성 완료: {len(df)}개 엔티티")

if __name__ == "__main__":
    BASE_DIR = "YOUR_PATH"  # 실제 경로로 수정해주세요
    
    create_category_excel(
        json_file_path=f"{BASE_DIR}/YOUR_FILE_NAME.json",
        output_file=f"{BASE_DIR}/YOUR_OUTPUT_FILE_NAME.csv"
    )