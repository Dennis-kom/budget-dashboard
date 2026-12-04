import datetime


class DataFormatter:
    @staticmethod
    def format_expense_data(who: str, title: str, amount: float, category: str, date_obj: datetime.date = None):
        """Formats the expense data into a list suitable for Google Sheets."""
        if date_obj is None:
            date_obj = datetime.date.today()
        return [who, title, amount, category, date_obj.strftime("%Y-%m-%d")]