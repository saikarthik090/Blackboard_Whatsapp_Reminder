import datetime as dt
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from reminder import TZ, new_state, parse_ics, plan_messages  # noqa: E402

NOW = dt.datetime(2026, 11, 27, 9, 0, tzinfo=TZ)


def item(uid, title, hours):
    return {"uid": uid, "title": title, "due": NOW + dt.timedelta(hours=hours)}


def initialized(items):
    _, state = plan_messages(items, new_state(), NOW)
    return state


def test_first_run_sends_welcome_and_learns_items():
    msgs, state = plan_messages([item("a", "Essay", 100)], new_state(), NOW)
    assert "tracker is live" in msgs[0]
    assert "a" in state["known"]


def test_second_run_is_silent():
    items = [item("a", "Essay", 100)]
    msgs, _ = plan_messages(items, initialized(items), NOW)
    assert msgs == []


def test_new_assignment_is_announced():
    state = initialized([item("a", "Essay", 100)])
    msgs, _ = plan_messages([item("a", "Essay", 100), item("b", "Quiz", 200)], state, NOW)
    assert any("New on Blackboard" in m and "Quiz" in m for m in msgs)


def test_only_most_urgent_reminder_sent():
    state = initialized([])
    msgs, state = plan_messages([item("a", "Lab", 5)], state, NOW)
    reminders = [m for m in msgs if "Due in" in m or "TOMORROW" in m or "days left" in m]
    assert len(reminders) == 1 and "6 hours" in reminders[0]
    # later run at the same time: no repeat
    msgs, _ = plan_messages([item("a", "Lab", 5)], state, NOW)
    assert msgs == []


def test_due_date_change_detected():
    state = initialized([item("a", "Essay", 100)])
    msgs, _ = plan_messages([item("a", "Essay", 150)], state, NOW)
    assert any("Due date changed" in m for m in msgs)


def test_morning_digest_once_per_day():
    items = [item("a", "Essay", 30)]
    state = initialized(items)
    state["last_digest"] = None
    msgs, state = plan_messages(items, state, NOW, name="Sai")
    assert any("Good morning Sai" in m for m in msgs)
    msgs, _ = plan_messages(items, state, NOW + dt.timedelta(hours=1))
    assert not any("Good morning" in m for m in msgs)


def test_parse_ics_handles_utc_and_all_day():
    raw = (b"BEGIN:VCALENDAR\nVERSION:2.0\n"
           b"BEGIN:VEVENT\nUID:x\nSUMMARY:A1 Due\nDTSTART:20261201T045900Z\nEND:VEVENT\n"
           b"BEGIN:VEVENT\nUID:y\nSUMMARY:Exam\nDTSTART;VALUE=DATE:20261210\nEND:VEVENT\n"
           b"END:VCALENDAR\n")
    items = {i["uid"]: i for i in parse_ics(raw)}
    assert items["x"]["due"].hour == 23 and items["x"]["due"].day == 30  # UTC -> Toronto
    assert items["y"]["due"].hour == 23 and items["y"]["due"].minute == 59
