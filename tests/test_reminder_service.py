from datetime import datetime,timezone,timedelta
from data.database import Database
from services.reminder_service import ReminderService

def test_reminders_are_saved_and_due_items_are_marked(tmp_path):
    db=Database(tmp_path/"potato.sqlite")
    service=ReminderService(db,"tester")
    due=(datetime.now(timezone.utc)+timedelta(minutes=5)).isoformat()
    service.add("Drink water",due)
    assert len(service.pending())==1
    fired=service.due((datetime.now(timezone.utc)+timedelta(minutes=6)).isoformat())
    assert len(fired)==1
    assert service.pending()==[]
