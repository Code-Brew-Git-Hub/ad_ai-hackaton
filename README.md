# Code&Brew · Filament Challenge 2026

**Трек A.** На входе полутоновые TIFF uint16, на выходе бинарные маски филаментов по кадрам. Вычитание плавного фона улучшило Dice на 18 из 18 отложенных записей. Цена улучшения — снижение Recall с 0,9133 до 0,8757.

[Отчёт](reports/report.md) · [Инструкция по запуску](RUN.md) · [Параметры A1_15](configs/final.json) · [Сводка test](results/test/summary.csv)

В распакованном архиве откройте **reports/report.html** в браузере. Сохраните структуру каталогов для отображения иллюстраций. Для чтения отчёта, таблиц и просмотра примеров Python не нужен.

## Быстрый старт

Для воспроизведения используйте Python 3.12.16 и CPU. Из корня проекта в PowerShell выполните команды ниже. Для демонстрации на двух опубликованных записях и для проверки контрольных данных следуйте [RUN.md](RUN.md).

~~~powershell
python -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements.txt
& $py -m pytest -q
~~~

Без данных пропускается интеграционный тест загрузки. Проверить опубликованные результаты отдельно можно командой `python -m pytest -q tests/test_validation.py` в установленном окружении. Для собственных изображений подготовьте отдельный каталог incoming с файлами ID.tif или ID/stack.tif.

~~~powershell
& $py predict.py --input incoming --config configs/final.json --output predictions/new
~~~

## Материалы исследования

| Этап | Что проверить |
|---|---|
| [Данные](README_DATA.md) | [72 записи](split.csv), группы 36/18/18, [ограничения прежнего разбиения](reports/data.md) |
| [Сегментация](reports/segmentation.md) | A0 и A1 с масштабами вычитания фона 15 и 30 px, тесты и замеры |
| [Протокол](README_METRICS.md) | Выбор на [validation](reports/metrics.md), затем сравнение на [test](reports/test.md) без нового подбора |
| [Реальная серия](results/real/per_frame.csv) | [Начало, середина и конец](results/figures/real_overview.png), [соседние кадры](results/figures/real_neighbors.png), [динамика](results/real/dynamics.png) без оценки точности |

## Воспроизведение иллюстраций

В отдельной копии после установки окружения выполните следующие команды. В data должны лежать только указанные ZIP и реальный TIFF. Новые результаты сохраняются отдельно от опубликованных.

~~~powershell
& $py -c "from download_data import fetch; import sys; sys.exit(0 if all(fetch(n) for n in ['motility_assay_sequence_01.tif','S0002.zip','S0012.zip','S0019.zip','S0064.zip']) else 1)"
& $py predict.py --input data --config configs/final.json --output predictions/examples
& $py visualize.py --data data --predictions predictions/examples --output reproduction/figures
& $py analyze_real.py --data data --predictions predictions/examples --output reproduction/real
~~~

README_DATA.md и README_METRICS.md описывают дополнительный аудит и полный эксперимент. Для получения масок достаточно зафиксированного алгоритма. Код и данные контроля нельзя использовать для повторной настройки.

[Сборка архива и порядок сдачи](SUBMISSION.md)
