import json
import openai
from tqdm import tqdm
from time import sleep
from dotenv import load_dotenv
import os

# .env 파일에서 환경 변수 로드
load_dotenv()

# OpenAI API 키 설정
openai.api_key = os.getenv("OPENAI_API_KEY")

# API 키가 제대로 설정되었는지 확인
if not openai.api_key:
    raise ValueError("OpenAI API 키가 설정되지 않았습니다. .env 파일을 확인해주세요.")

def create_extraction_prompt(text, category):
    """단일 카테고리에 대한 추출 프롬프트 템플릿 생성"""
    return f"""다음 텍스트에서 '{category}' 카테고리에 해당하는 구체적인 엔티티들을 추출해주세요.
    
텍스트:
{text}

다음 JSON 형식으로 응답해주세요:
{{
    "{category}": ["엔티티1", "엔티티2", ...]
}}

주의사항:
- 텍스트에 실제로 존재하는 엔티티만 추출하세요
- 중복된 엔티티는 한 번만 포함하세요
- 확실하지 않은 경우는 제외하세요
- 엔티티가 없다면 빈 리스트를 반환하세요
"""

def validate_entities(extracted, category):
    """단일 카테고리에 대한 엔티티 검증"""
    if not isinstance(extracted.get(category, []), list):
        return {category: []}
    return extracted

def split_text(text, max_length=3000):
    """긴 텍스트를 더 작은 청크로 분할"""
    words = text.split()
    chunks = []
    current_chunk = []
    current_length = 0
    
    for word in words:
        current_length += len(word) + 1  # +1 for space
        if current_length > max_length:
            chunks.append(' '.join(current_chunk))
            current_chunk = [word]
            current_length = len(word)
        else:
            current_chunk.append(word)
    
    if current_chunk:
        chunks.append(' '.join(current_chunk))
    return chunks

def merge_extracted_entities(extracted_list, category):
    """단일 카테고리에 대한 엔티티 병합"""
    merged = set()
    for extracted in extracted_list:
        merged.update(extracted.get(category, []))
    return {category: list(merged)}

def extract_entities(chunk_file, category, output_file, start_idx=0):
    client = openai.OpenAI()
    results = []
    error_logs = []
    
    # 이전 결과 불러오기 (중단점 복구)
    if start_idx > 0:
        try:
            with open(output_file, 'r', encoding='utf-8') as f:
                results = json.load(f)
        except FileNotFoundError:
            pass
    
    with open(chunk_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    for idx, line in enumerate(tqdm(lines[start_idx:], initial=start_idx)):
        try:
            data = json.loads(line)
            text = data['text']
            text_chunks = split_text(text)
            extracted_list = []
            
            for text_chunk in text_chunks:
                try:
                    response = client.chat.completions.create(
                        model="gpt-4o-mini",
                        messages=[
                            {"role": "system", "content": "당신은 텍스트에서 'YOUR_CATEGORY' 카테고리의 엔티티를 정확하게 추출하는 전문가입니다."},
                            {"role": "user", "content": create_extraction_prompt(text_chunk, category)}
                        ],
                        temperature=0.3
                    )
                    
                    response_text = response.choices[0].message.content.strip()
                    
                    if not response_text:
                        raise ValueError("Empty response from API")
                    
                    try:
                        chunk_extracted = json.loads(response_text)
                    except json.JSONDecodeError as e:
                        print(f"JSON 파싱 오류 (인덱스 {idx}): {str(e)}")
                        print(f"원본 응답: {response_text}")
                        chunk_extracted = {category: []}
                    
                    extracted_list.append(chunk_extracted)
                    sleep(0.5)
                
                except Exception as e:
                    error_msg = f"청크 처리 중 오류 발생 (인덱스 {idx}): {str(e)}"
                    print(error_msg)
                    error_logs.append(error_msg)
                    continue
            
            if extracted_list:
                extracted = merge_extracted_entities(extracted_list, category)
                extracted = validate_entities(extracted, category)
                
                result = {
                    'id': data.get('id', ''),
                    'text': text,
                    'entities': extracted
                }
                results.append(result)
                
                if (idx + 1) % 10 == 0:
                    save_results(results, output_file)
                    
        except Exception as e:
            error_msg = f"텍스트 처리 중 오류 발생 (인덱스 {idx}): {str(e)}"
            print(error_msg)
            error_logs.append(error_msg)
            continue
    
    save_results(results, output_file)
    
    if error_logs:
        with open('error_logs.txt', 'w', encoding='utf-8') as f:
            f.write('\n'.join(error_logs))

def save_results(results, output_file):
    """결과를 파일에 저장"""
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    # 기본 경로 설정
    BASE_DIR = "YOUR_PATH"  # 실제 경로로 수정해주세요
    
    # 단일 카테고리 설정
    category = "YOUR_CATEGORY"
    
    # 파일 경로 설정 - 새로운 json 파일 사용
    input_file = os.path.join(BASE_DIR, "YOUR_FILE_NAME.json")  # 파일명만 변경
    output_file = os.path.join(BASE_DIR, "YOUR_OUTPUT_FILE_NAME.json")
    
    # 청크 처리
    print(f"\n=== {category} 카테고리 샘플 50개 처리 시작 ===")
    extract_entities(
        chunk_file=input_file,
        category=category,
        output_file=output_file,
        start_idx=0
    )