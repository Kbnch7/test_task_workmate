from src.service.base_report_generator import ReportGenerator


def get_clickbait_report(file_paths: list[str]) -> ReportGenerator:
    report_generator = ReportGenerator(
        file_paths,
        filters=[['ctr', '>', 15], ['retention_rate', '<', 40]],
        result_columns=['title', 'ctr', 'retention_rate'],
        sort_fields=['ctr']
    )
    return report_generator
