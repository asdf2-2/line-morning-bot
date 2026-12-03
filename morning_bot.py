import os
import random
import requests
from datetime import datetime

CWA_API_KEY = os.environ["CWA_API_KEY"].strip()
LINE_TOKEN = os.environ["LINE_TOKEN"].strip()
CITIES = ["雲林縣", "高雄市"]

MORNING_QUOTES = [
    "No cross, no crown. 不經歷風雨，怎麼遇見彩虹",
    "In the dull and boring world, there is also occasional luck. 枯燥無味的世界，總會有小確幸",
    "Treat yourself well. 善待你自己",
    "No fear of words, no fear of years. 不懼人言，不畏歲月",
    "Better late than never. 只要開始，雖晚不遲",
    "Don’t let the past steal your present. 別讓過去悄悄偷走了你的當下",
    "Be cheerful and hopeful. 樂觀向上，充滿希望",
    "Have the ability to love oneself, have the strength to love others. 有能力愛自己，有餘力愛別人",
    "Spend your life in your own way. 用自己喜歡的方式過一生。",
    "Life is short and you deserve to be happy. 生命苦短，你應該過的開心點。",
    "Time is that we do not come loose. 時光不老，我們不散。",
    "You can’t be perfect but you can be unique. 你不能十全十美，但你能獨一無二。",
    "You don’t have time to be timid. 人生沒有時間膽怯。",
    "It’s up to you how far you’ll go. 能走多遠取決於你自己。",
    "To laugh at yourself is to love yourself. 學會自嘲也是愛自己的一種表現。",
    "Make each day your masterpiece. 讓每一天成為你的傑作。",
    "Above all, don’t lie to yourself. 最重要的是不要欺騙自己。",
    "Don’t compare your life with others. There’s no comparison between the sun and the moon. They shine when it’s their time. 別拿你的人生和別人的比較。太陽和月亮沒有可比性。它們都在屬於自己的時刻發光。",
    "The greatest test of courage on earth is to bear defeat without losing heart. 世界上對勇氣的最大考驗是忍受失敗而不喪失信心。",
    "Only they who fulfill their duties in everyday matters will fulfill them on great occasions. 只有在日常生活中盡責的人才會在重大時刻盡責。",
    "The shortest way to do many things is to only one thing at a time. 做許多事情的捷徑就是一次只做一件事。",
    "All things in their being are good for something. 天生我才必有用。",
    "There’s only one corner of the universe you can be sure of improving, and that’s your own self. 這個宇宙中只有一個角落你肯定可以改進，那就是你自己。",
    "Difficult circumstances serve as a textbook of life for people. 困難坎坷是人們的生活教科書。",
    "The world is like a mirror: Frown at it and it frowns at you; smile, and it smiles too. 世界猶如一面鏡子：朝它皺眉它就朝你皺眉，朝它微笑它也朝你微笑。",
    "Failure is the mother of success. 失敗乃成功之母。",

]

NIGHT_QUOTES = [
    "滷安美麗動人優雅賢慧聰明伶俐!!!",
    "勾錐勾錐姿賢 美麗過動人!",
    "超級無敵可愛的小包子姿賢晚安",
    "來自小臘腸的問候! 晚安包子",
    "晚安猴子   祝妳好眠!",
    "小心半夜我姐翻妳衣櫃哦",
    "貓耳包子 滷蛋晚安!",
    "祝妳好夢!夢中親親",
    "小心肝姿賢我很愛妳",
]

def get_quote(quotes):
    return random.choice(quotes)


def fetch_all_weather():
    url = "https://opendata.cwa.gov.tw/api/v1/rest/datastore/F-C0032-001"
    response = requests.get(url, params={"Authorization": CWA_API_KEY}, timeout=10)
    response.raise_for_status()
    return response.json()["records"]["location"]


def format_weather(locations, city, slot):
    """slot=0 最近的時段，slot=1 下一個時段（約 12 小時後）"""
    target = next((loc for loc in locations if loc["locationName"] == city), None)
    if target is None:
        return f"找不到 {city} 的天氣資料"

    info = {}
    for element in target["weatherElement"]:
        info[element["elementName"]] = element["time"][slot]["parameter"]["parameterName"]

    rain = int(info["PoP"])
    umbrella = "記得帶傘 ☂️" if rain >= 30 else "不用帶傘 😎"
    return (
        f"【{city}】\n"
        f"{info['Wx']}，{info['MinT']}–{info['MaxT']}°C\n"
        f"降雨機率 {rain}%，{info['CI']}\n"
        f"{umbrella}"
    )


def broadcast_line(text):
    response = requests.post(
        "https://api.line.me/v2/bot/message/broadcast",
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {LINE_TOKEN}",
        },
        json={"messages": [{"type": "text", "text": text}]},
        timeout=10,
    )
    print("LINE 狀態碼：", response.status_code, response.text)


if __name__ == "__main__":
    hour = datetime.now().hour
    if 5 <= hour < 18:
        greeting = "早安猴！🐵 今天的天氣："
        slot = 0
        closing = "今日佳句："
        quotes = MORNING_QUOTES
    else:
        greeting = "晚安猴～🌙 今天辛苦了\n接下來的天氣預報："
        slot = 0 if hour < 5 else 1
        closing = "睡前一句："
        quotes = NIGHT_QUOTES

    try:
        locations = fetch_all_weather()
        weather_text = "\n\n".join(format_weather(locations, c, slot) for c in CITIES)
    except Exception as e:
        print("抓天氣失敗：", e)
        weather_text = "今天抓不到天氣資料，出門前自己看一下天空吧 🌤️"

    text = f"{greeting}\n\n{weather_text}\n\n{closing}\n{get_quote(quotes)}"
    broadcast_line(text)
