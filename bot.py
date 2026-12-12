import os
import requests
import time
import telegram
from dotenv import load_dotenv
from pprint import pprint


def main():
    load_dotenv()
    dvmn_token = os.environ['DVMN_TOKEN']
    chat_id = os.environ['CHAT_ID']
    tg_token = os.environ['TG_TOKEN']
    bot = telegram.Bot(token=tg_token)

    url_dvmn = 'https://dvmn.org/api/long_polling/'
    headers = {'Authorization': f'Token {dvmn_token}'}
    timestamp = None
    while True:
        payload = {'timestamp': timestamp}
        try:
            response = requests.get(
                url_dvmn,
                headers=headers,
                params=payload,
                timeout=95
            )
            response.raise_for_status()
            review_information = response.json()
            pprint(review_information)
            if review_information['status'] == 'found':
                timestamp = review_information['last_attempt_timestamp']
                for attempt in review_information['new_attempts']:
                    if attempt['is_negative']:
                        text = (
                            f'У вас проверили работу «{attempt["lesson_title"]}».\n'
                            'К сожалению, в работе нашлись ошибки.\n'
                            f'Ссылка на урок: {attempt["lesson_url"]}'
                        )
                        bot.send_message(chat_id=chat_id, text=text)
                    else:
                        text = (
                            f'У вас проверили работу «{attempt["lesson_title"]}».\n'
                            'Преподавателю всё понравилось, можно приступать к следующему уроку!\n'
                            f'Ссылка на урок: {attempt["lesson_url"]}'
                        )
                        bot.send_message(chat_id=chat_id, text=text)
            elif review_information['status'] == 'timeout':
                timestamp = review_information['timestamp_to_request']
        except requests.exceptions.ReadTimeout:
            continue
        except requests.exceptions.ConnectionError:
            time.sleep(5)


if __name__ == '__main__':
    main()
