import os
import requests
from dotenv import load_dotenv


# Загружаем API-ключ из файла .env
load_dotenv()
API_KEY = os.getenv("FACEIT_API_KEY")

# Адрес FACEIT API
BASE_URL = "https://open.faceit.com/data/v4"

# Заголовки запросов
headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Accept": "application/json"
}


# 1. Поиск игрока по никнейму
def get_player(nickname):
    try:
        response = requests.get(
            f"{BASE_URL}/players",
            headers=headers,
            params={"nickname": nickname},
            timeout=15
        )

        if response.status_code == 200:
            return response.json()

        elif response.status_code == 404:
            print(f"Игрок {nickname} не найден.")

        elif response.status_code == 401:
            print("Ошибка авторизации. Проверь API-ключ.")

        elif response.status_code == 429:
            print("Слишком много запросов. Попробуй позже.")

        else:
            print("Ошибка запроса:", response.status_code)

    except requests.exceptions.Timeout:
        print("Ошибка: сервер FACEIT слишком долго отвечает.")

    except requests.exceptions.ConnectionError:
        print("Ошибка: нет подключения к интернету.")

    except requests.exceptions.RequestException as error:
        print("Ошибка при отправке запроса:", error)

    except ValueError:
        print("Ошибка: сервер вернул некорректные данные.")

    return None


# 2. Получение статистики игрока
def get_player_stats(player_id):
    try:
        response = requests.get(
            f"{BASE_URL}/players/{player_id}/stats/cs2",
            headers=headers,
            timeout=15
        )

        if response.status_code == 200:
            return response.json()

        elif response.status_code == 401:
            print("Ошибка авторизации. Проверь API-ключ.")

        elif response.status_code == 404:
            print("Статистика игрока не найдена.")

        elif response.status_code == 429:
            print("Слишком много запросов. Попробуй позже.")

        else:
            print("Ошибка получения статистики:", response.status_code)

    except requests.exceptions.Timeout:
        print("Ошибка: сервер FACEIT слишком долго отвечает.")

    except requests.exceptions.ConnectionError:
        print("Ошибка: нет подключения к интернету.")

    except requests.exceptions.RequestException as error:
        print("Ошибка при отправке запроса:", error)

    except ValueError:
        print("Ошибка: сервер вернул некорректные данные.")

    return None


# 3. Расчёт Win Rate
def calculate_win_rate(wins, matches):
    if matches <= 0:
        return 0

    return round(wins / matches * 100, 2)


# 4. Получение числового значения
def get_number(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


# 5. Получение всех необходимых данных игрока
def get_player_data(nickname):
    player = get_player(nickname)

    if player is None:
        return None

    player_id = player.get("player_id")

    if not player_id:
        print("Ошибка: не удалось получить ID игрока.")
        return None

    stats = get_player_stats(player_id)

    if stats is None:
        return None

    cs2 = player.get("games", {}).get("cs2", {})
    lifetime = stats.get("lifetime", {})

    wins = get_number(lifetime.get("Wins"))
    matches = get_number(lifetime.get("Matches"))

    if wins is None:
        wins = 0

    if matches is None:
        matches = 0

    return {
        "nickname": player.get("nickname", nickname),
        "elo": get_number(cs2.get("faceit_elo")),
        "level": get_number(cs2.get("skill_level")),
        "matches": matches,
        "wins": wins,
        "win_rate": calculate_win_rate(wins, matches),
        "kd": get_number(lifetime.get("Average K/D Ratio")),
        "adr": get_number(lifetime.get("ADR")),
        "headshots": get_number(lifetime.get("Average Headshots %")),
        "entry_rate": get_number(lifetime.get("Entry Success Rate")),
        "longest_streak": get_number(lifetime.get("Longest Win Streak"))
    }


# 6. Вывод информации об одном игроке
def show_player_info(player):
    print("\n--- ПРОФИЛЬ ИГРОКА ---")
    print("Никнейм:", player["nickname"])
    print("ELO:", player["elo"])
    print("Уровень:", player["level"])

    print("\n--- ПОДРОБНАЯ СТАТИСТИКА ---")
    print("Матчей:", player["matches"])
    print("Побед:", player["wins"])
    print("Win Rate:", player["win_rate"], "%")
    print("K/D:", player["kd"])
    print("ADR:", player["adr"])
    print("Headshots:", player["headshots"], "%")
    print("Entry Success Rate:", player["entry_rate"])
    print("Максимальная серия побед:", player["longest_streak"])


# 7. Сравнение двух игроков
def compare_players(player1, player2):
    metrics = [
        ("ELO", "elo", ""),
        ("Уровень", "level", ""),
        ("Матчи", "matches", ""),
        ("Победы", "wins", ""),
        ("Win Rate", "win_rate", "%"),
        ("K/D", "kd", ""),
        ("ADR", "adr", ""),
        ("Headshots", "headshots", "%"),
        ("Entry Success Rate", "entry_rate", ""),
        ("Макс. серия побед", "longest_streak", "")
    ]

    print("\n" + "=" * 76)
    print("СРАВНЕНИЕ ИГРОКОВ")
    print("=" * 76)

    print(
        f"{'Показатель':<24} | "
        f"{player1['nickname']:<17} | "
        f"{player2['nickname']:<17} | "
        f"{'Лучший':<10}"
    )

    print("-" * 76)

    for label, key, unit in metrics:
        value1 = player1[key]
        value2 = player2[key]

        if value1 is None:
            display1 = "Нет данных"
        else:
            display1 = f"{value1:g}{unit}"

        if value2 is None:
            display2 = "Нет данных"
        else:
            display2 = f"{value2:g}{unit}"

        if value1 is None or value2 is None:
            winner = "—"

        elif value1 > value2:
            winner = player1["nickname"]

        elif value2 > value1:
            winner = player2["nickname"]

        else:
            winner = "Ничья"

        print(
            f"{label:<24} | "
            f"{display1:<17} | "
            f"{display2:<17} | "
            f"{winner:<10}"
        )

    print("=" * 76)


# 8. Главная функция программы
def main():
    if not API_KEY:
        print("Ошибка: API-ключ не найден!")
        return

    nickname1 = input("Введите никнейм первого игрока: ").strip()

    if not nickname1:
        print("Ошибка: никнейм не может быть пустым.")
        return

    nickname2 = input("Введите никнейм второго игрока: ").strip()

    if not nickname2:
        print("Ошибка: никнейм не может быть пустым.")
        return

    print("\nПолучаем данные первого игрока...")
    player1 = get_player_data(nickname1)

    if player1 is None:
        return

    print("\nПолучаем данные второго игрока...")
    player2 = get_player_data(nickname2)

    if player2 is None:
        return

    show_player_info(player1)
    show_player_info(player2)

    compare_players(player1, player2)


# Запуск программы
if __name__ == "__main__":
    main()