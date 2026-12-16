#!/usr/bin/env python3
"""Вечерний вопрос от наставника. Только отправляет — ничего не принимает."""
import os, sys, json, random, datetime, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
TOKEN = os.environ.get("BOT_TOKEN", "")
CHAT = os.environ.get("CHAT_ID", "")


def api(method, data=None):
    url = f"https://api.telegram.org/bot{TOKEN}/{method}"
    body = json.dumps(data or {}).encode()
    req = urllib.request.Request(url, body, {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.load(r)


def find_chat():
    res = api("getUpdates", {"limit": 100})
    chat = None
    for upd in res.get("result", []):
        msg = upd.get("message") or upd.get("edited_message") or {}
        if msg.get("chat"):
            chat = msg["chat"]["id"]
    return chat


def pick(seq):
    return seq[datetime.date.today().toordinal() % len(seq)]


def compose(now):
    data = json.load(open(os.path.join(HERE, "content.json"), encoding="utf-8"))
    if now.month == 12 and now.day >= 20:
        q = pick(data["year_end"])
        return f"🕯 Итоги года. Вопрос {now.day - 19}.\n\n{q}"
    if now.day == 1:
        q = pick(data["monthly"])
        return f"🌒 Начало месяца. {data['months'][now.month - 1]}.\n\n{q}"
    if now.weekday() == 6:
        w = pick(data["weekly"])
        return (f"🕯 Воскресный вечер.\n\nНеделя «{w['theme']}».\n\n"
                f"Практика: {w['practice']}.\n\n{w['question']}\n\n{w['verse']}")
    if now.month == 1 and now.day <= 5:
        q = pick(data["goals"])
        return f"🌟 Новый год. {q}"
    d = pick(data["daily"])
    return (f"🌙 Добрый вечер.\n\nПрактика: {d['p']}.\n\nВопрос: {d['q']}\n\n"
            "Ответь себе — мне не нужно видеть ответ.")


def main():
    now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=3)))
    text = compose(now)
    if "--dry" in sys.argv:
        print(text)
        return
    if not TOKEN:
        sys.exit("BOT_TOKEN не задан")
    chat = CHAT or find_chat()
    if not chat:
        sys.exit("CHAT_ID не задан и не найден (напиши боту /start в Telegram)")
    api("sendMessage", {"chat_id": chat, "text": text})
    print("Отправлено:", text.splitlines()[2][:60])


if __name__ == "__main__":
    main()
