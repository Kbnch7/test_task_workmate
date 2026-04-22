import argparse

from rich.box import ROUNDED
from rich.live import Live
from rich.table import Table

from src.service.router import route


def main():
    # Работа с аргументами
    parser = argparse.ArgumentParser()
    parser.add_argument('--files', nargs='+', type=str, help='file path', required=True)
    parser.add_argument(
        '--report',
        nargs=1,
        type=str,
        help='report name',
        required=True
    )
    args = parser.parse_args()
    files = args.files
    report = args.report[0]

    # Создание отчета
    report_generator = None
    try:
        report_generator = route(report, files)
    except Exception as e:
        print(e)
        return

    # Вывод результатов отчета
    table = Table(
        title=f'Отчет "{report.capitalize()}"',
        title_style="italic",
        box=ROUNDED,
        header_style="bold white",
        border_style="bright_blue",
        row_styles=["none"],
        expand=False
    )
    for column in report_generator.result_columns:
        table.add_column(column)
    with Live(table, refresh_per_second=100):
        for row in report_generator.generate_report():
            table.add_row(*row)

if __name__ == '__main__':
    main()
