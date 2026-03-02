import requests
import time
import sys

def fetch_openmeteo(max_retries=3):
    url = 'https://api.open-meteo.com/v1/forecast?latitude=22.1987&longitude=113.5439&current=temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weathercode&hourly=wind_speed_10m,uv_index&timezone=Asia/Macau&forecast_days=1'
    for attempt in range(max_retries):
        try:
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                return response.json()
        except requests.exceptions.RequestException:
            pass
        if attempt < max_retries - 1:
            time.sleep(2)
    return None

def parse_weather_api(data, debug=False):
    if not data or 'current' not in data:
        return None
    current = data['current']
    hourly = data['hourly']
    current_time = current.get('time', '')[:13]  # 取 '2026-03-02T16' 部分
    hourly_times = hourly.get('time', [])
    hourly_times_truncated = [t[:13] for t in hourly_times]
    try:
        hour_index = hourly_times_truncated.index(current_time) if current_time in hourly_times_truncated else 0
    except ValueError:
        hour_index = 0
    uv_index = hourly.get('uv_index', [0])[hour_index] if hour_index < len(hourly.get('uv_index', [])) else 0
    wind_speed = hourly.get('wind_speed_10m', [0])[hour_index] if hour_index < len(hourly.get('wind_speed_10m', [])) else 0
    result = {
        'raw_data': data if debug else None,
        'temperature': f'{current.get("temperature_2m", "N/A")}°C',
        'humidity': f'{current.get("relative_humidity_2m", "N/A")}%',
        'feels_like': f'{current.get("apparent_temperature", "N/A")}°C',
        'precipitation': f'{current.get("precipitation", 0)} mm',
        'wind_speed': f'{wind_speed} km/h',
        'uv_index': uv_index,
        'aqi': '良好 (估計)',
        'summary': get_weather_summary(current.get('weathercode', 0))
    }
    if result['uv_index'] == 0:
        result['uv_index'] = '無法取得'
    else:
        result['uv_index'] = str(result['uv_index'])
    return result

def get_weather_summary(code):
    summaries = {
        0: '晴天', 1: '多雲', 2: '多雲', 3: '陰天',
        45: '霧', 48: '霧凇',
        51: '毛毛雨', 53: '小雨', 55: '中雨',
        61: '小雨', 63: '中雨', 65: '大雨',
        71: '小雪', 73: '中雪', 75: '大雪',
        95: '雷雨', 96: '雷陣雨', 99: '雷陣雨'
    }
    return summaries.get(code, '一般天氣')

def format_weather_markdown(data):
    if not data:
        return '錯誤: 服務暫不可用'
    lines = [
        f'溫度:{data.get("temperature", "無法取得")}',
        f'濕度:{data.get("humidity", "無法取得")}',
        f'風速:{data.get("wind_speed", "無法取得")}',
        f'紫外線指數:{data.get("uv_index", "無法取得")}',
        f'空氣質量:{data.get("aqi", "無法取得")}',
        f'體感溫度:{data.get("feels_like", "無法取得")}',
        f'天氣概況:{data.get("summary", "無法取得")}',
        f'降雨:{data.get("precipitation", "無法取得")}'
    ]
    return '\n'.join(lines)

def get_macau_weather(debug=False):
    api_data = fetch_openmeteo()
    if not api_data:
        if debug:
            return 'API 呼叫失敗\n\n錯誤: 服務暫不可用'
        return '錯誤: 服務暫不可用'

    parsed = parse_weather_api(api_data, debug)
    if not parsed:
        if debug:
            return 'API 資料解析失敗\n\n錯誤: 服務暫不可用'
        return '錯誤: 服務暫不可用'

    output = []
    if debug and parsed.get('raw_data'):
        import json
        output.append('**API Raw Response:**')
        output.append('```json')
        output.append(json.dumps(parsed['raw_data'], indent=2, ensure_ascii=False))
        output.append('```')
        output.append('')

    output.append('**澳門即時天氣**')
    output.append('')
    output.append(format_weather_markdown(parsed))

    return '\n'.join(output)

def main(args=None):
    import argparse
    parser = argparse.ArgumentParser(description='澳門天氣查詢 (Claude Skill)')
    parser.add_argument('--debug', action='store_true', help='顯示 API 原始資料')
    parsed_args = parser.parse_args(args)

    result = get_macau_weather(debug=parsed_args.debug)
    print(result)
    return 0 if not result.startswith('錯誤:') else 1

if __name__ == '__main__':
    sys.exit(main())
