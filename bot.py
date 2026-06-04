import time
from telegram import Bot
from config import BOT_TOKEN, CHAT_ID
from jobs import get_ams_jobs, get_germany_jobs, filter_jobs

bot = Bot(token=BOT_TOKEN)


def format_job(job):
    return (
        f"💼 {job['title']}\n"
        f"🏢 {job.get('company','')}\n"
        f"📍 {job.get('location','')}\n"
        f"🔗 {job['link']}"
    )


def send_jobs():

    all_jobs = []

    all_jobs += get_ams_jobs()
    all_jobs += get_germany_jobs()

    jobs = filter_jobs(all_jobs)

    if not jobs:
        bot.send_message(CHAT_ID, "😕 ماكاين حتى Job جديد اليوم")
        return

    message = "⚡ Jobs ديال اليوم:\n\n"

    for job in jobs[:10]:
        message += format_job(job) + "\n\n"

    bot.send_message(CHAT_ID, message)


if __name__ == "__main__":

    while True:
        send_jobs()
        time.sleep(86400)  # 24h
