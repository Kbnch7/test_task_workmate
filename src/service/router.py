from src.service.reports.clickbait import get_clickbait_report


def route(report_name: str, file_paths: list):
    match report_name:
        case 'clickbait':
            report_generator = get_clickbait_report(file_paths)
        case _:
            raise ValueError(f'Report "{report_name}" not found')
    return report_generator
