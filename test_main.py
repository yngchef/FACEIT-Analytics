from main import calculate_win_rate


# Тест 1. Обычный сценарий
assert calculate_win_rate(308, 618) == 49.84

# Тест 2. Все матчи выиграны
assert calculate_win_rate(10, 10) == 100.0

# Тест 3. Все матчи проиграны
assert calculate_win_rate(0, 10) == 0.0

# Тест 4. Нет сыгранных матчей
assert calculate_win_rate(0, 0) == 0

print("Все тесты успешно пройдены!")