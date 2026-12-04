import datetime
import re
import gspread
from pathlib import Path
import streamlit as st
from google.oauth2.service_account import Credentials

class GoogleSheet:
    def __init__(self):
        # 1. התחברות באמצעות קובץ ה-Service Account
        self.SCOPES = [
            "https://www.googleapis.com/auth/spreadsheets",
            "https://www.googleapis.com/auth/drive",
        ]
        self.service_account_file_path = (Path(__file__).resolve().parents[1] / ".streamlit" / "service_account.json")  # נתיב לקובץ ה-Service Account שלך

        if "gcp_service_account" in st.secrets:
            creds_info = dict(st.secrets["gcp_service_account"])
            self.creds = Credentials.from_service_account_info(
                creds_info, scopes=self.SCOPES
            )
        elif os.path.exists(service_account_file_path):
            self.creds = Credentials.from_service_account_file(
                service_account_file_path, scopes=self.SCOPES
            )
        else:
            raise FileNotFoundError(
                "Missing gcp_service_account in st.secrets and local service_account.json file."
            )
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
                    f"נרשמה הוצאה: {title} ({amount} ₪) תחת '{category}' ע\"י {who}.\n"
                    f"מצב קטגוריה ({month_sheet_name}): נוצלו {actual} מתוך {budget} ({pct}) | "
                    f"יתרה: {remaining} | סטטוס: {status}"
                )

        return f"✅ נרשמה הוצאה: {title} ({amount} ₪), אך הקטגוריה '{category}' לא נמצאה ב-main."

    def list_month_sheets(self) -> list[str]:
        """מחזיר את שמות הגיליונות החודשיים (למשל "12-2026"), מהחדש לישן."""
        months = [ws.title for ws in self.sh.worksheets() if re.fullmatch(r"\d{1,2}-\d{4}", ws.title)]
        return sorted(months, key=lambda t: (int(t.split("-")[1]), int(t.split("-")[0])), reverse=True)

    def get_status(self, month_sheet_name: str | None = None) -> list[dict]:
        """בוחר את החודש בתא B1 ב-main ומחזיר את מצב התקציב לכל קטגוריה (שורות 3 עד 10)."""
        if month_sheet_name is None:
            today = datetime.date.today()
            month_sheet_name = f"{today.month}-{today.year}"

        ws_main = self.sh.worksheet("main")
        ws_main.update_acell("B1", month_sheet_name)

        # ערכים גולמיים (מספרים ולא טקסט מעוצב) עבור: קטגוריה | תקציב | בפועל | יתרה | אחוז ניצול | סטטוס
        rows = ws_main.get("A3:F10", value_render_option="UNFORMATTED_VALUE")

        status = []
        for row in rows:
            row = list(row) + [""] * (6 - len(row))
            category = str(row[0]).strip()
            if not category:
                continue
            status.append(
                {
                    "category": category,
                    "budget": _to_number(row[1]),
                    "actual": _to_number(row[2]),
                    "remaining": _to_number(row[3]),
                    "pct": _to_number(row[4], percent=True),
                    "status": str(row[5]).strip(),
                }
            )
        return status


def _to_number(value, percent: bool = False) -> float:
    """ממיר ערך מהגיליון למספר. אחוזים מוחזרים כשבר (45% -> 0.45)."""
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).replace("₪", "").replace(",", "").strip()
    if not text:
        return 0.0
    is_percent_text = text.endswith("%")
    try:
        number = float(text.rstrip("%"))
    except ValueError:
        return 0.0
    return number / 100 if (percent and is_percent_text) else number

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