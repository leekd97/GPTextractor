import json
import tiktoken
from statistics import mean
from tqdm import tqdm
import os

def count_tokens(text):
    encoder = tiktoken.encoding_for_model("gpt-4o-mini")
    return len(encoder.encode(text))

def calculate_average_tokens():
    template = """다음 텍스트에서 'YOUR_CATEGORY' 카테고리에 해당하는 구체적인 엔티티들을 추출해주세요.

                Instruction:
                    - 텍스트에 실제로 존재하는 엔티티만 추출하세요
                    - 중복된 엔티티는 한 번만 포함하세요
                    - 엔티티가 없다면 빈 리스트를 반환하세요
                    
                    다음 JSON 형식으로 응답해주세요:
                    {
                        "YOUR_CATEGORY": ["엔티티1", "엔티티2", ...]
                    }   
    
                    텍스트:
                    {text}

                """

    try:
        # tiktoken 인코더 초기화
        enc = tiktoken.get_encoding("cl100k_base")
        
        # 템플릿의 토큰 수 계산
        template_tokens = len(enc.encode(template))
        print(f"프롬프트 템플릿 토큰 수: {template_tokens}")
        
        # JSON 파일 읽기
        with open('C4/음료_sample_50_cleaned.json', 'r', encoding='utf-8') as f:
            data = [json.loads(line) for line in f]
        
        # 각 텍스트의 토큰 수 계산 (템플릿 + 텍스트)
        total_token_counts = []
        for item in tqdm(data):
            text = item['text']
            text_tokens = len(enc.encode(text))
            total_tokens = template_tokens + text_tokens
            total_token_counts.append(total_tokens)
            
        # 통계 계산
        avg_tokens = mean(total_token_counts)
        max_tokens = max(total_token_counts)
        min_tokens = min(total_token_counts)
        
        print(f"\n분석 결과:")
        print(f"평균 총 토큰 수 (템플릿 + 텍스트): {avg_tokens:.2f}")
        print(f"최대 총 토큰 수: {max_tokens}")
        print(f"최소 총 토큰 수: {min_tokens}")
        print(f"분석된 총 row 수: {len(total_token_counts)}")
        
    except Exception as e:
        print(f"오류 발생: {str(e)}")

def calculate_cost(rows=1, input_tokens=4500, output_tokens=20):
    # GPT-4o mini 요금 (1M 토큰 당)
    INPUT_COST_PER_1M = 0.15  # $0.15 per 1M tokens
    OUTPUT_COST_PER_1M = 0.60  # $0.60 per 1M tokens
    
    # 총 토큰 수 계산
    total_input_tokens = input_tokens * rows
    total_output_tokens = output_tokens * rows
    
    # 비용 계산 (반올림하지 않음)
    input_cost = (total_input_tokens / 1_000_000) * INPUT_COST_PER_1M
    output_cost = (total_output_tokens / 1_000_000) * OUTPUT_COST_PER_1M
    total_cost = input_cost + output_cost
    
    print(f"\n비용 추정 (row 수: {rows:,}개):")
    print(f"입력 토큰 수: {total_input_tokens:,}")
    print(f"출력 토큰 수: {total_output_tokens:,}")
    print(f"입력 토큰 비용: ${input_cost:.10f}")
    print(f"출력 토큰 비용: ${output_cost:.10f}")
    print(f"총 예상 비용: ${total_cost:.10f}")
    
    return total_cost

if __name__ == "__main__":
    # 1개 row에 대한 비용
    print("=== 1개 row 처리 비용 ===")
    calculate_cost(rows=1)
    
    # 160만개 row에 대한 비용
    print("\n=== 160만개 row 처리 비용 ===")
    calculate_cost(rows=1_600_000)
    
    # 1500만개 row에 대한 비용
    print("\n=== 1500만개 row 처리 비용 ===")
    calculate_cost(rows=15_000_000)