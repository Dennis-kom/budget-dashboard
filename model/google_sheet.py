import datetime
import gspread
from google.oauth2.service_account import Credentials

class GoogleSheet:
    def __init__(self):
        # 1. התחברות באמצעות קובץ ה-Service Account
        self.SCOPES = [
            "https://www.googleapis.com/auth/spreadsheets",
            "https://www.googleapis.com/auth/drive",
        ]
        self.service_account_file_path: str = ".streamlit/service_account.json"  # נתיב לקובץ ה-Service Account שלך

        #todo: update the correct connection method
        self.creds = Credentials.from_service_account_file(self.service_account_file_path, scopes=self.SCOPES)
        self.gc = gspread.authorize(self.creds)

        # פתיחת הקובץ לפי שם (או לפי open_by_url עם ה-URL של הקובץ שלך)
        self.sh = self.gc.open("expences")

    def add_expense(self, who: str, title: str, amount: float, category: str, date_obj: datetime.date = None):
        """מוסיף הוצאה לגיליון החודשי ומחזיר סטטוס תקציב מעודכן מול גיליון main."""
        if date_obj is None:
            date_obj = datetime.date.today()

        # שם הגיליון החודשי בפורמט שלך: למשל "12-2026" או "1-2027"
        month_sheet_name = f"{date_obj.month}-{date_obj.year}"
        ws_month = self.sh.worksheet(month_sheet_name)

        # הוספת שורה לפי סדר העמודות בגיליון: תאריך | מי רשם | כותרת ההוצאה | סכום (₪) | סיווג
        date_str = date_obj.strftime("%d/%m/%Y")
        ws_month.append_row(
            [date_str, who, title, amount, category],
            value_input_option="USER_ENTERED",
        )

        # עדכון החודש הנבחר בתא B1 ב-main ובדיקת יתרה וסטטוס לקטגוריה
        ws_main = self.sh.worksheet("main")
        ws_main.update_acell("B1", month_sheet_name)

        records = ws_main.get_all_values()
        # שורות 3 עד 10 ב-main מכילות את 8 הקטגוריות (אינדקסים 2 עד 9 בפייתון)
        for row in records[2:10]:
            if row[0].strip() == category.strip():
                budget, actual, remaining, pct, status = row[1], row[2], row[3], row[4], row[5]
                return (
                    f"✅ נרשמה הוצאה: {title} ({amount} ₪) תחת '{category}' ע\"י {who}.\n"
                    f"📊 מצב קטגוריה ({month_sheet_name}): נוצלו {actual} מתוך {budget} ({pct}) | "
                    f"יתרה: {remaining} | סטטוס: {status}"
                )

        return f"✅ נרשמה הוצאה: {title} ({amount} ₪), אך הקטגוריה '{category}' לא נמצאה ב-main."

    # דוגמת הרצה לבדיקה:
if __name__ == "__main__":
    gs = GoogleSheet()
    reply = gs.add_expense(
        who="דניס",
        title="ארוחת צהריים",
        amount=85.0,
        category="מסעדות ובתי קפה",
        date_obj=datetime.date(2026, 12, 15),
        )
    print(reply)