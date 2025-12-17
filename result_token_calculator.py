import tiktoken
import json

def calculate_tokens_and_cost_gpt4mini(data):
    # GPT-4 토크나이저 사용
    encoder = tiktoken.encoding_for_model("gpt-4o-mini")
    
    total_input_tokens = 0
    total_output_tokens = 0
    total_rows = len(data)
    
    for row in data:
        # 입력 텍스트의 토큰 수 계산
        input_tokens = len(encoder.encode(row['text']))
        total_input_tokens += input_tokens
        
        # 출력된 엔티티의 토큰 수 계산
        output_text = str(row['entities'])
        output_tokens = len(encoder.encode(output_text))
        total_output_tokens += output_tokens
    
    # GPT-4o mini 기준 비용 계산 
    # 입력: $0.15/1M tokens ($0.00015/1K)
    # 출력: $0.60/1M tokens ($0.0006/1K)
    input_cost = (total_input_tokens / 1_000_000) * 0.15
    output_cost = (total_output_tokens / 1_000_000) * 0.60
    total_cost = input_cost + output_cost
    
    return {
        "총 데이터 수": total_rows,
        "평균 입력 토큰 수": round(avg_input_tokens := total_input_tokens / total_rows, 2),
        "평균 출력 토큰 수": round(avg_output_tokens := total_output_tokens / total_rows, 2),
        "총 입력 토큰 수": total_input_tokens,
        "총 출력 토큰 수": total_output_tokens,
        "예상 총 비용 (USD)": round(total_cost, 6),
        "입력 비용 (USD)": round(input_cost, 6),
        "출력 비용 (USD)": round(output_cost, 6)
    }

def calculate_avg_output_tokens(data):
    total_tokens = 0
    total_rows = len(data)
    
    for row in data:
        # entities 문자열의 길이만 계산
        entities_str = str(row['entities'])
        total_tokens += len(entities_str)
    
    return total_tokens / total_rows

# json 파일에서 데이터 읽기
with open('YOUR_PATH/YOUR_FILE_NAME.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

avg_tokens = calculate_avg_output_tokens(data)
print(f"출력 토큰의 평균 길이: {avg_tokens:.2f}")

result = calculate_tokens_and_cost_gpt4mini(data)
for key, value in result.items():
    print(f"{key}: {value}")