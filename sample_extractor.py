import json
import random
import os

def extract_random_samples(input_file, output_file, sample_size=50):
    try:
        # 입력 파일 읽기
        with open(input_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        total_rows = len(lines)
        print(f"전체 row 수: {total_rows}")
        
        # 랜덤하게 50개 선택
        selected_rows = random.sample(lines, sample_size)
        
        # 결과 저장
        with open(output_file, 'w', encoding='utf-8') as f:
            for row in selected_rows:
                f.write(row)
        
        print(f"\n{sample_size}개의 샘플이 성공적으로 추출되어 {output_file}에 저장되었습니다.")
        
    except FileNotFoundError:
        print(f"파일을 찾을 수 없습니다: {input_file}")
    except Exception as e:
        print(f"오류 발생: {str(e)}")

if __name__ == "__main__":
    BASE_DIR = "YOUR_PATH"  # 실제 경로로 수정해주세요
    INPUT_FILE = os.path.join(BASE_DIR, "extracted_YOUR_CATEGORY", "YOUR_FILE_NAME.json")
    OUTPUT_FILE = os.path.join(BASE_DIR, "YOUR_OUTPUT_FILE_NAME.json")
    
    print("샘플 추출 시작...")
    extract_random_samples(INPUT_FILE, OUTPUT_FILE)