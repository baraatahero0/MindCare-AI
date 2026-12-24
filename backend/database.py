import json
import os
from datetime import datetime, timedelta

from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    Float,
    DateTime,
    Text,
    ForeignKey,
    text,
)
from sqlalchemy.orm import declarative_base, relationship, sessionmaker


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_PATH = os.path.join(BASE_DIR, "mindcare_demo.db")
DATABASE_URL = f"sqlite:///{DATABASE_PATH}"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, index=True)
    full_name = Column(String, default="")
    email = Column(String, unique=True, index=True, nullable=True)
    password_hash = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    profile = relationship("UserProfile", back_populates="user", uselist=False)
    sessions = relationship("ChatSession", back_populates="user")
    daily_checkins = relationship("DailyCheckin", back_populates="user")
    auth_sessions = relationship("AuthSession", back_populates="user")


class AuthSession(Base):
    __tablename__ = "auth_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), index=True, nullable=False)
    token_hash = Column(String, unique=True, index=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    expires_at = Column(DateTime, nullable=True)
    revoked_at = Column(DateTime, nullable=True)

    user = relationship("User", back_populates="auth_sessions")


class UserProfile(Base):
    __tablename__ = "user_profile"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), unique=True, index=True, nullable=False)
    display_name = Column(String, default="Demo Student")
    email = Column(String, default="student@university.edu")
    age = Column(Integer, nullable=True)
    gender = Column(String, default="")
    university = Column(String, default="")
    course = Column(String, default="")
    year_level = Column(String, default="")
    emergency_contact = Column(String, default="")
    preferred_language = Column(String, default="English")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="profile")


class ChatSession(Base):
    __tablename__ = "chat_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), index=True, nullable=False)
    started_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="sessions")
    messages = relationship("ChatMessage", back_populates="session")
    detections = relationship("Detection", back_populates="session")


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("chat_sessions.id"), index=True, nullable=False)
    user_id = Column(String, ForeignKey("users.id"), index=True, nullable=False)
    role = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True, nullable=False)

    session = relationship("ChatSession", back_populates="messages")


class Detection(Base):
    __tablename__ = "detections"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), index=True, nullable=False)
    session_id = Column(Integer, ForeignKey("chat_sessions.id"), index=True, nullable=False)
    user_message_id = Column(Integer, ForeignKey("chat_messages.id"), nullable=False)
    assistant_message_id = Column(Integer, ForeignKey("chat_messages.id"), nullable=False)
    final_label = Column(String, index=True, nullable=False)
    emotion = Column(String, default="Neutral")
    confidence = Column(Float, nullable=True)
    risk_level = Column(String, index=True, default="none")
    distress_score = Column(Float, default=0.0)
    safety_status = Column(String, default="Stable")
    recommended_action = Column(String, default="Normal Check-in")
    response_generation_source = Column(String, default="gpt_direct")
    retrieval_label = Column(String, nullable=True)
    sources_json = Column(Text, default="[]")
    timestamp = Column(DateTime, default=datetime.utcnow, index=True, nullable=False)

    session = relationship("ChatSession", back_populates="detections")


class DailyCheckin(Base):
    __tablename__ = "daily_checkins"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), index=True, nullable=False)
    note_text = Column(Text, nullable=False)
    final_label = Column(String, index=True, nullable=False)
    emotion = Column(String, default="Neutral")
    confidence = Column(Float, nullable=True)
    risk_level = Column(String, index=True, default="none")
    distress_score = Column(Float, default=0.0)
    decision_source = Column(String, default="bert_lstm")
    suggested_action = Column(Text, default="Normal Check-in")
    safety_response = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True, nullable=False)

    user = relationship("User", back_populates="daily_checkins")


def ensure_database_schema():
    with engine.begin() as connection:
        tables = {
            row[0]
            for row in connection.execute(
                text("SELECT name FROM sqlite_master WHERE type='table'")
            )
        }

        if "users" not in tables:
            return

        user_columns = {
            row[1]
            for row in connection.exec_driver_sql("PRAGMA table_info(users)")
        }

        if "full_name" not in user_columns:
            connection.exec_driver_sql("ALTER TABLE users ADD COLUMN full_name VARCHAR DEFAULT ''")

        if "email" not in user_columns:
            connection.exec_driver_sql("ALTER TABLE users ADD COLUMN email VARCHAR")

        if "password_hash" not in user_columns:
            connection.exec_driver_sql("ALTER TABLE users ADD COLUMN password_hash VARCHAR")


def init_db():
    Base.metadata.create_all(bind=engine)
    ensure_database_schema()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_or_create_user(db, user_id):
    if not user_id:
        raise ValueError("user_id is required")

    user = db.get(User, user_id)

    if user is None:
        user = User(
            id=user_id,
            full_name="",
            email=None,
        )
        db.add(user)
        db.flush()

    if user.profile is None:
        user.profile = UserProfile(
            user_id=user_id,
            display_name=user.full_name or "MindCare User",
            email=user.email or "",
        )
        db.add(user.profile)
        db.flush()

    return user


def serialize_profile(profile):
    return {
        "user_id": profile.user_id,
        "display_name": profile.display_name or "",
        "email": profile.email or "",
        "age": profile.age,
        "gender": profile.gender or "",
        "university": profile.university or "",
        "course": profile.course or "",
        "year_level": profile.year_level or "",
        "emergency_contact": profile.emergency_contact or "",
        "preferred_language": profile.preferred_language or "English",
        "updated_at": profile.updated_at.isoformat(timespec="seconds") if profile.updated_at else None,
    }


def parse_sources(sources_json):
    try:
        return json.loads(sources_json or "[]")
    except json.JSONDecodeError:
        return []


def label_to_emotion(label):
    mapping = {
        "normal": "Neutral",
        "academic_stress": "Stress",
        "anxiety": "Anxiety",
        "depression": "Sadness",
        "crisis": "High Risk",
    }
    return mapping.get(label, "Neutral")


def label_color(label_or_emotion):
    colors = {
        "normal": "#94a3b8",
        "Neutral": "#94a3b8",
        "academic_stress": "#f97316",
        "Stress": "#f97316",
        "anxiety": "#a855f7",
        "Anxiety": "#a855f7",
        "depression": "#3b82f6",
        "Sadness": "#3b82f6",
        "crisis": "#ef4444",
        "High Risk": "#ef4444",
        "Positive": "#10b981",
    }
    return colors.get(label_or_emotion, "#94a3b8")


def mood_from_distress(score):
    score = float(score or 0.0)
    return max(1, min(10, round((1.0 - score) * 10)))


def build_empty_dashboard():
    days = [datetime.utcnow().date() - timedelta(days=offset) for offset in reversed(range(7))]
    return {
        "stats": {
            "todayMood": 10,
            "todayMoodText": "No check-ins yet",
            "latestEmotion": "Neutral",
            "latestEmotionConfidence": 0,
            "avgDistress": 0.0,
            "totalConversations": 0,
            "totalCheckins": 0,
        },
        "weekly_detection_counts": [],
        "daily_distress_trend": [
            {"date": day.isoformat(), "day": day.strftime("%a"), "score": 0.0}
            for day in days
        ],
        "risk_level_summary": [],
        "latest_detections": [],
        "distressTrend": [
            {"day": day.strftime("%a"), "score": 0.0}
            for day in days
        ],
        "emotionDistribution": [
            {"name": "Neutral", "value": 1, "color": label_color("Neutral")}
        ],
        "moodHistory": [
            {"day": day.strftime("%a"), "rating": 10}
            for day in days
        ],
        "recentEntries": [],
    }


def serialize_chat_detection_item(detection):
    user_message = detection_user_message(detection)
    assistant_message = detection_assistant_message(detection)
    return {
        "id": f"chat-{detection.id}",
        "raw_id": detection.id,
        "source_type": "chat",
        "source_label": "Chat",
        "session_id": detection.session_id,
        "timestamp": detection.timestamp.isoformat(timespec="seconds"),
        "timestamp_label": detection.timestamp.strftime("%d %b %Y, %H:%M"),
        "date_obj": detection.timestamp,
        "label": detection.final_label,
        "emotion": detection.emotion or label_to_emotion(detection.final_label),
        "confidence": detection.confidence,
        "risk_level": detection.risk_level,
        "distress_score": float(detection.distress_score or 0.0),
        "safety_status": detection.safety_status,
        "recommended_action": detection.recommended_action,
        "response_generation_source": detection.response_generation_source,
        "retrieval_label": detection.retrieval_label,
        "sources": parse_sources(detection.sources_json),
        "user_text": user_message.content if user_message else "",
        "assistant_text": assistant_message.content if assistant_message else "",
    }


def serialize_checkin_item(checkin):
    return {
        "id": f"checkin-{checkin.id}",
        "raw_id": checkin.id,
        "source_type": "daily_checkin",
        "source_label": "Daily Check-in",
        "session_id": None,
        "timestamp": checkin.created_at.isoformat(timespec="seconds"),
        "timestamp_label": checkin.created_at.strftime("%d %b %Y, %H:%M"),
        "date_obj": checkin.created_at,
        "label": checkin.final_label,
        "emotion": checkin.emotion or label_to_emotion(checkin.final_label),
        "confidence": checkin.confidence,
        "risk_level": checkin.risk_level,
        "distress_score": float(checkin.distress_score or 0.0),
        "safety_status": "Crisis Support Activated" if checkin.risk_level == "high" else "Stable",
        "recommended_action": checkin.suggested_action,
        "response_generation_source": "daily_checkin",
        "retrieval_label": None,
        "sources": [],
        "user_text": checkin.note_text,
        "assistant_text": checkin.safety_response or checkin.suggested_action,
    }


def get_dashboard_items(db, user_id):
    chat_items = [
        serialize_chat_detection_item(detection)
        for detection in db.query(Detection).filter(Detection.user_id == user_id).all()
    ]
    checkin_items = [
        serialize_checkin_item(checkin)
        for checkin in db.query(DailyCheckin).filter(DailyCheckin.user_id == user_id).all()
    ]
    return sorted(chat_items + checkin_items, key=lambda item: item["date_obj"])


def build_dashboard_summary(db, user_id):
    now = datetime.utcnow()
    week_start = now - timedelta(days=6)
    items = get_dashboard_items(db, user_id)

    if not items:
        return build_empty_dashboard()

    latest = items[-1]
    weekly = [item for item in items if item["date_obj"] >= week_start]

    counts_by_label = {}
    counts_by_risk = {}
    daily_scores = {}

    for item in weekly:
        counts_by_label[item["label"]] = counts_by_label.get(item["label"], 0) + 1
        counts_by_risk[item["risk_level"]] = counts_by_risk.get(item["risk_level"], 0) + 1
        day_key = item["date_obj"].date().isoformat()
        daily_scores.setdefault(day_key, []).append(float(item["distress_score"] or 0.0))

    days = [now.date() - timedelta(days=offset) for offset in reversed(range(7))]
    daily_distress_trend = []
    mood_history = []

    for day in days:
        day_key = day.isoformat()
        scores = daily_scores.get(day_key, [])
        avg_score = round(sum(scores) / len(scores), 3) if scores else 0.0
        daily_distress_trend.append({
            "date": day_key,
            "day": day.strftime("%a"),
            "score": avg_score,
        })
        mood_history.append({
            "day": day.strftime("%a"),
            "rating": mood_from_distress(avg_score),
        })

    avg_distress = round(
        sum(float(item["distress_score"] or 0.0) for item in weekly) / len(weekly),
        3,
    ) if weekly else 0.0

    latest_items = list(reversed(items[-5:]))

    emotion_distribution = [
        {
            "name": label_to_emotion(label),
            "label": label,
            "value": count,
            "color": label_color(label),
        }
        for label, count in counts_by_label.items()
    ] or [{"name": "Neutral", "label": "normal", "value": 1, "color": label_color("normal")}]

    return {
        "stats": {
            "todayMood": mood_from_distress(latest["distress_score"]),
            "todayMoodText": latest["label"].replace("_", " ").title(),
            "latestEmotion": latest["emotion"] or label_to_emotion(latest["label"]),
            "latestEmotionConfidence": round(float(latest["confidence"] or 0.0) * 100),
            "avgDistress": avg_distress,
            "totalConversations": db.query(Detection.session_id).filter(Detection.user_id == user_id).distinct().count(),
            "totalCheckins": db.query(DailyCheckin).filter(DailyCheckin.user_id == user_id).count(),
        },
        "weekly_detection_counts": [
            {"label": label, "count": count}
            for label, count in counts_by_label.items()
        ],
        "daily_distress_trend": daily_distress_trend,
        "risk_level_summary": [
            {"risk_level": risk_level, "count": count}
            for risk_level, count in counts_by_risk.items()
        ],
        "latest_detections": [strip_internal_date(item) for item in latest_items],
        "distressTrend": daily_distress_trend,
        "emotionDistribution": emotion_distribution,
        "moodHistory": mood_history,
        "recentEntries": [
            {
                "id": item["id"],
                "date": item["timestamp_label"],
                "mood": f"{mood_from_distress(item['distress_score'])}/10",
                "emotion": item["emotion"],
                "source": item["source_label"],
                "preview": f'"{item["user_text"][:80]}"',
                "distress": item["distress_score"],
            }
            for item in latest_items
        ],
    }


def strip_internal_date(item):
    clean = dict(item)
    clean.pop("date_obj", None)
    return clean


def serialize_detection_item(detection):
    item = serialize_chat_detection_item(detection)
    item["id"] = detection.id
    item.pop("date_obj", None)
    return item


def detection_user_message(detection):
    return SessionLocal.object_session(detection).get(ChatMessage, detection.user_message_id)


def detection_assistant_message(detection):
    return SessionLocal.object_session(detection).get(ChatMessage, detection.assistant_message_id)


def build_dashboard_history(db, user_id, limit=50):
    items = list(reversed(get_dashboard_items(db, user_id)[-limit:]))
    return [dashboard_history_row(item) for item in items]


def dashboard_history_row(item):
    return {
        "id": item["id"],
        "source_type": item["source_type"],
        "source_label": item["source_label"],
        "session_id": item["session_id"],
        "date": item["timestamp_label"],
        "duration": "1 min",
        "emotion": item["emotion"],
        "summary": make_history_summary(item),
        "distress": item["distress_score"],
        "label": item["label"],
        "risk_level": item["risk_level"],
        "user_text": item["user_text"],
        "assistant_text": item["assistant_text"],
        "sources": item["sources"],
    }


def build_chat_history(db, user_id, limit=50):
    detections = (
        db.query(Detection)
        .filter(Detection.user_id == user_id)
        .order_by(Detection.timestamp.desc())
        .limit(limit)
        .all()
    )

    items = []

    for detection in detections:
        serialized = serialize_detection_item(detection)
        items.append({
            "id": detection.id,
            "session_id": detection.session_id,
            "date": serialized["timestamp_label"],
            "duration": "1 min",
            "emotion": serialized["emotion"],
            "summary": make_history_summary(serialized),
            "distress": serialized["distress_score"],
            "label": serialized["label"],
            "risk_level": serialized["risk_level"],
            "user_text": serialized["user_text"],
            "assistant_text": serialized["assistant_text"],
            "sources": serialized["sources"],
        })

    return items


def make_history_summary(item):
    source_label = item.get("source_label") or "Chat"
    user_text = item.get("user_text") or "Conversation check-in"
    assistant_text = item.get("assistant_text") or ""

    if len(user_text) > 70:
        user_text = user_text[:67] + "..."

    if len(assistant_text) > 90:
        assistant_text = assistant_text[:87] + "..."

    if source_label == "Daily Check-in":
        return f"Daily note: {user_text} | Suggested action: {assistant_text}"

    return f"User: {user_text} | MindCare: {assistant_text}"


def create_chat_session(db, user_id):
    get_or_create_user(db, user_id)
    session = ChatSession(user_id=user_id)
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


def get_valid_chat_session(db, user_id, session_id=None):
    if session_id:
        session = (
            db.query(ChatSession)
            .filter(ChatSession.id == session_id, ChatSession.user_id == user_id)
            .first()
        )
        if session:
            return session

    session = ChatSession(user_id=user_id)
    db.add(session)
    db.flush()
    return session


def save_chat_interaction(db, user_id, user_message, chat_response, session_id=None):
    get_or_create_user(db, user_id)
    session = get_valid_chat_session(db, user_id, session_id)

    now = datetime.utcnow()
    user_msg = ChatMessage(
        session_id=session.id,
        user_id=user_id,
        role="user",
        content=user_message,
        timestamp=now,
    )
    assistant_msg = ChatMessage(
        session_id=session.id,
        user_id=user_id,
        role="assistant",
        content=chat_response["reply"],
        timestamp=now,
    )
    db.add_all([user_msg, assistant_msg])
    db.flush()

    raw_result = chat_response.get("raw_result", {})
    detection = Detection(
        user_id=user_id,
        session_id=session.id,
        user_message_id=user_msg.id,
        assistant_message_id=assistant_msg.id,
        final_label=chat_response["label"],
        emotion=chat_response["emotion"],
        confidence=chat_response.get("confidence"),
        risk_level=chat_response["risk_level"],
        distress_score=chat_response["distress_score"],
        safety_status=chat_response["safety_status"],
        recommended_action=chat_response["recommended_action"],
        response_generation_source=raw_result.get("response_generation_source", "gpt_direct"),
        retrieval_label=raw_result.get("retrieval_category") or raw_result.get("advice_label"),
        sources_json=json.dumps(chat_response.get("sources", [])),
        timestamp=now,
    )
    db.add(detection)
    session.updated_at = now
    db.commit()
    db.refresh(detection)

    return detection


def save_daily_checkin(db, user_id, payload):
    get_or_create_user(db, user_id)
    now = datetime.utcnow()
    checkin = DailyCheckin(
        user_id=user_id,
        note_text=payload["note_text"],
        final_label=payload["final_label"],
        emotion=payload["emotion"],
        confidence=payload.get("confidence"),
        risk_level=payload["risk_level"],
        distress_score=payload["distress_score"],
        decision_source=payload["decision_source"],
        suggested_action=payload["suggested_action"],
        safety_response=payload.get("safety_response"),
        created_at=now,
    )
    db.add(checkin)
    db.commit()
    db.refresh(checkin)
    return checkin


def serialize_daily_checkin(checkin):
    return {
        "id": checkin.id,
        "user_id": checkin.user_id,
        "note_text": checkin.note_text,
        "final_label": checkin.final_label,
        "emotion": checkin.emotion or label_to_emotion(checkin.final_label),
        "confidence": checkin.confidence,
        "risk_level": checkin.risk_level,
        "distress_score": float(checkin.distress_score or 0.0),
        "decision_source": checkin.decision_source,
        "suggested_action": checkin.suggested_action,
        "safety_response": checkin.safety_response,
        "crisis_detected": checkin.final_label == "crisis" or checkin.risk_level in ["high", "medium"],
        "created_at": checkin.created_at.isoformat(timespec="seconds"),
        "timestamp_label": checkin.created_at.strftime("%d %b %Y, %H:%M"),
    }


def build_daily_checkin_history(db, user_id, limit=25):
    checkins = (
        db.query(DailyCheckin)
        .filter(DailyCheckin.user_id == user_id)
        .order_by(DailyCheckin.created_at.desc())
        .limit(limit)
        .all()
    )
    return [serialize_daily_checkin(checkin) for checkin in checkins]


def delete_daily_checkin(db, user_id, checkin_id):
    checkin = (
        db.query(DailyCheckin)
        .filter(DailyCheckin.id == checkin_id, DailyCheckin.user_id == user_id)
        .first()
    )

    if checkin is None:
        return False

    db.delete(checkin)
    db.commit()
    return True


def delete_chat_session(db, user_id, session_id):
    session = (
        db.query(ChatSession)
        .filter(ChatSession.id == session_id, ChatSession.user_id == user_id)
        .first()
    )

    if session is None:
        return False

    db.query(Detection).filter(
        Detection.session_id == session_id,
        Detection.user_id == user_id,
    ).delete(synchronize_session=False)
    db.query(ChatMessage).filter(
        ChatMessage.session_id == session_id,
        ChatMessage.user_id == user_id,
    ).delete(synchronize_session=False)
    db.delete(session)
    db.commit()

    return True


def clear_chat_history(db, user_id):
    session_ids = [
        row[0]
        for row in db.query(ChatSession.id)
        .filter(ChatSession.user_id == user_id)
        .all()
    ]

    if not session_ids:
        return 0

    db.query(Detection).filter(
        Detection.user_id == user_id,
        Detection.session_id.in_(session_ids),
    ).delete(synchronize_session=False)
    db.query(ChatMessage).filter(
        ChatMessage.user_id == user_id,
        ChatMessage.session_id.in_(session_ids),
    ).delete(synchronize_session=False)
    deleted_count = db.query(ChatSession).filter(
        ChatSession.user_id == user_id,
        ChatSession.id.in_(session_ids),
    ).delete(synchronize_session=False)
    db.commit()

    return deleted_count
