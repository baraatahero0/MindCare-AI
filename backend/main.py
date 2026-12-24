from datetime import datetime
from typing import Optional, List, Dict, Any
from uuid import uuid4

# Load .env (e.g. OPENAI_API_KEY) before the other imports.
try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

from fastapi import Depends, FastAPI, Header, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session

from auth_utils import (
    create_session_token,
    hash_password,
    hash_session_token,
    normalize_email,
    verify_password,
)
from database import (
    AuthSession,
    User,
    UserProfile,
    build_chat_history,
    build_daily_checkin_history,
    build_dashboard_history,
    build_dashboard_summary,
    clear_chat_history,
    create_chat_session,
    delete_chat_session,
    delete_daily_checkin,
    get_db,
    get_or_create_user,
    init_db,
    save_chat_interaction,
    save_daily_checkin,
    serialize_daily_checkin,
    serialize_profile,
)
from response_generator import generate_response
from safe_predictor import safe_predict


app = FastAPI(
    title="Smart Student Mental Wellness Assistant API",
    description="FastAPI backend for Safety Gate, BERT-LSTM classifier, RAG, GPT response generation, and local SQLite persistence.",
    version="1.2.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    init_db()


class ChatRequest(BaseModel):
    user_id: Optional[str] = None
    message: str
    session_id: Optional[int] = None


class ChatSessionCreateRequest(BaseModel):
    user_id: Optional[str] = None


class SourceItem(BaseModel):
    source_name: str
    source_url: Optional[str] = ""


class ChatResponse(BaseModel):
    user_id: str
    timestamp: str
    session_id: Optional[int] = None

    emotion: str
    label: str
    confidence: Optional[float]

    distress_score: float
    safety_status: str
    risk_level: str
    recommended_action: str

    reply: str
    crisis_detected: bool
    decision_source: str

    sources: List[SourceItem]
    raw_result: Dict[str, Any]


class DailyCheckinRequest(BaseModel):
    user_id: Optional[str] = None
    note_text: str


class DailyCheckinResponse(BaseModel):
    id: int
    user_id: str
    note_text: str
    final_label: str
    emotion: str
    confidence: Optional[float]
    risk_level: str
    distress_score: float
    decision_source: str
    suggested_action: str
    safety_response: Optional[str] = None
    crisis_detected: bool
    created_at: str
    timestamp_label: str


class ProfileUpdate(BaseModel):
    display_name: Optional[str] = None
    email: Optional[str] = None
    age: Optional[int] = None
    gender: Optional[str] = None
    university: Optional[str] = None
    course: Optional[str] = None
    year_level: Optional[str] = None
    emergency_contact: Optional[str] = None
    preferred_language: Optional[str] = None


class RegisterRequest(BaseModel):
    full_name: str
    email: str
    password: str
    confirm_password: str


class LoginRequest(BaseModel):
    email: str
    password: str


class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str
    confirm_new_password: str


LABEL_TO_FRONTEND_EMOTION = {
    "normal": "Neutral",
    "academic_stress": "Stress",
    "anxiety": "Anxiety",
    "depression": "Sadness",
    "crisis": "High Risk"
}


LABEL_TO_RECOMMENDED_ACTION = {
    "normal": "Normal Check-in",
    "academic_stress": "Academic Coping Steps",
    "anxiety": "Grounding Exercise",
    "depression": "Supportive Check-in",
    "crisis": "Immediate Safety Support"
}


DAILY_ACTION_BY_LABEL = {
    "normal": "Keep it simple today: protect your routine, take one proper break, and write one thing that went okay.",
    "academic_stress": "Write down your tasks and deadlines, pick the most urgent one, and start with one small step before taking a short break.",
    "anxiety": "Pause for a short grounding exercise, slow your breathing, and choose one manageable next action instead of solving everything at once.",
    "depression": "Aim for one small reachable action today and consider telling someone you trust if this feeling keeps affecting your routine.",
    "crisis": "Immediate Safety Support",
}


def compute_distress_score(label, risk_level, confidence, override=None):
    """
    Convert backend label/risk into a frontend-friendly distress score.
    The frontend displays distress_score as 0.0 to 1.0.
    """

    if override is not None:
        return float(override)

    if risk_level == "high":
        return 0.98

    if risk_level == "medium":
        return 0.82

    base_scores = {
        "normal": 0.10,
        "academic_stress": 0.55,
        "anxiety": 0.70,
        "depression": 0.75,
        "crisis": 0.95
    }

    base = base_scores.get(label, 0.30)

    if confidence is None:
        return base

    adjusted = base + (float(confidence) * 0.05)
    return min(round(adjusted, 4), 1.0)


def get_safety_status(label, risk_level, decision_source, override=None):
    if override:
        return override

    if decision_source == "safety_gate" and risk_level == "high":
        return "Crisis Support Activated"

    if decision_source == "safety_gate" and risk_level == "medium":
        return "Safety Support Recommended"

    if label in ["anxiety", "depression", "academic_stress"]:
        return "Support Recommended"

    return "Stable"


def normalize_risk_level(risk_level):
    if risk_level == "high":
        return "high"

    if risk_level == "medium":
        return "medium"

    if risk_level == "none":
        return "none"

    return "low"


def build_chat_response(request: ChatRequest):
    result = generate_response(request.message.strip())

    raw_label = result["final_label"]
    label = result.get("display_label_override") or raw_label
    confidence = result.get("display_confidence_override", result["confidence"])
    risk_level = result["risk_level"]
    decision_source = result["decision_source"]

    emotion = result.get("emotion_override") or LABEL_TO_FRONTEND_EMOTION.get(label, "Neutral")
    distress_score = compute_distress_score(
        label=label,
        risk_level=risk_level,
        confidence=confidence,
        override=result.get("distress_score_override")
    )
    safety_status = get_safety_status(
        label=label,
        risk_level=risk_level,
        decision_source=decision_source,
        override=result.get("safety_status_override")
    )

    recommended_action = result.get("recommended_action_override") or LABEL_TO_RECOMMENDED_ACTION.get(
        label,
        "Normal Check-in"
    )

    crisis_detected = (
        label == "crisis"
        or decision_source == "safety_gate"
        or risk_level in ["high", "medium"]
    )

    return {
        "user_id": request.user_id or "",
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "session_id": request.session_id,

        "emotion": emotion,
        "label": label,
        "confidence": confidence,

        "distress_score": distress_score,
        "safety_status": safety_status,
        "risk_level": normalize_risk_level(risk_level),
        "recommended_action": recommended_action,

        "reply": result["response"],
        "crisis_detected": crisis_detected,
        "decision_source": decision_source,

        "sources": result["sources"],
        "raw_result": result
    }


def build_daily_checkin_payload(user_id, note_text):
    prediction = safe_predict(note_text)
    raw_label = prediction["final_label"]
    decision_source = prediction["decision_source"]
    risk_level = normalize_risk_level(prediction["risk_level"])
    confidence = prediction.get("final_confidence")
    safety_response = None

    if raw_label == "crisis" and decision_source == "safety_gate":
        label = "crisis"
        confidence = None
        risk_level = risk_level if risk_level in ["high", "medium"] else "high"
        suggested_action = prediction.get("response") or DAILY_ACTION_BY_LABEL["crisis"]
        safety_response = suggested_action
    elif raw_label == "crisis":
        # BERT-only crisis predictions are not allowed to trigger emergency handling.
        # Safety Gate is the authority for crisis routing.
        label = "normal"
        confidence = None
        risk_level = "none"
        suggested_action = DAILY_ACTION_BY_LABEL["normal"]
    else:
        label = raw_label
        suggested_action = DAILY_ACTION_BY_LABEL.get(label, DAILY_ACTION_BY_LABEL["normal"])

    emotion = LABEL_TO_FRONTEND_EMOTION.get(label, "Neutral")
    distress_score = compute_distress_score(label, risk_level, confidence)

    return {
        "user_id": user_id,
        "note_text": note_text,
        "final_label": label,
        "emotion": emotion,
        "confidence": confidence,
        "risk_level": risk_level,
        "distress_score": distress_score,
        "decision_source": decision_source,
        "suggested_action": suggested_action,
        "safety_response": safety_response,
    }


def validate_password_fields(password, confirm_password):
    if password != confirm_password:
        raise HTTPException(status_code=400, detail="Passwords do not match.")

    if len(password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters.")


def serialize_auth_user(user):
    profile = user.profile
    return {
        "id": user.id,
        "full_name": user.full_name or (profile.display_name if profile else ""),
        "email": user.email or (profile.email if profile else ""),
        "created_at": user.created_at.isoformat(timespec="seconds") if user.created_at else None,
    }


def create_auth_session(db, user):
    raw_token = create_session_token()
    session = AuthSession(
        user_id=user.id,
        token_hash=hash_session_token(raw_token),
    )
    db.add(session)
    db.flush()
    return raw_token


def get_auth_context(
    authorization: Optional[str] = Header(default=None),
    db: Session = Depends(get_db),
):
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required.",
        )

    raw_token = authorization.split(" ", 1)[1].strip()
    if not raw_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required.",
        )

    session = (
        db.query(AuthSession)
        .filter(
            AuthSession.token_hash == hash_session_token(raw_token),
            AuthSession.revoked_at.is_(None),
        )
        .first()
    )

    if session is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired session.",
        )

    user = db.get(User, session.user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid user session.",
        )

    if user.profile is None:
        user.profile = UserProfile(
            user_id=user.id,
            display_name=user.full_name or "",
            email=user.email or "",
        )
        db.add(user.profile)
        db.flush()

    return {
        "user": user,
        "session": session,
    }


def get_current_user(context: Dict[str, Any] = Depends(get_auth_context)):
    return context["user"]


@app.get("/")
def root():
    return {
        "message": "Smart Student Mental Wellness Assistant API is running.",
        "status": "ok"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(timespec="seconds")
    }


@app.post("/auth/register")
def register(request: RegisterRequest, db: Session = Depends(get_db)):
    full_name = request.full_name.strip()
    email = normalize_email(request.email)

    if not full_name:
        raise HTTPException(status_code=400, detail="Full name is required.")

    if not email:
        raise HTTPException(status_code=400, detail="Email is required.")

    validate_password_fields(request.password, request.confirm_password)

    existing_user = db.query(User).filter(User.email == email).first()
    if existing_user:
        raise HTTPException(status_code=409, detail="An account with this email already exists.")

    user = User(
        id=str(uuid4()),
        full_name=full_name,
        email=email,
        password_hash=hash_password(request.password),
    )
    db.add(user)
    db.flush()

    profile = UserProfile(
        user_id=user.id,
        display_name=full_name,
        email=email,
        preferred_language="English",
    )
    db.add(profile)
    token = create_auth_session(db, user)
    db.commit()
    db.refresh(user)

    return {
        "token": token,
        "user": serialize_auth_user(user),
    }


@app.post("/auth/login")
def login(request: LoginRequest, db: Session = Depends(get_db)):
    email = normalize_email(request.email)
    user = db.query(User).filter(User.email == email).first()

    if user is None or not verify_password(request.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password.")

    token = create_auth_session(db, user)
    db.commit()
    db.refresh(user)

    return {
        "token": token,
        "user": serialize_auth_user(user),
    }


@app.get("/auth/me")
def auth_me(current_user: User = Depends(get_current_user)):
    return serialize_auth_user(current_user)


@app.post("/auth/logout")
def logout(
    context: Dict[str, Any] = Depends(get_auth_context),
    db: Session = Depends(get_db),
):
    context["session"].revoked_at = datetime.utcnow()
    db.commit()
    return {"status": "logged_out"}


@app.put("/auth/change-password")
def change_password(
    request: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not verify_password(request.current_password, current_user.password_hash):
        raise HTTPException(status_code=400, detail="Current password is incorrect.")

    validate_password_fields(request.new_password, request.confirm_new_password)
    current_user.password_hash = hash_password(request.new_password)
    db.commit()

    return {"status": "password_changed"}


@app.post("/chat/session")
def start_chat_session(
    request: Optional[ChatSessionCreateRequest] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    user_id = current_user.id
    session = create_chat_session(db, user_id)
    return {
        "user_id": user_id,
        "session_id": session.id,
        "started_at": session.started_at.isoformat(timespec="seconds"),
    }


@app.post("/chat", response_model=ChatResponse)
def chat(
    request: ChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    user_message = request.message.strip()

    if not user_message:
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty."
        )

    request.message = user_message
    request.user_id = current_user.id

    response = build_chat_response(request)
    detection = save_chat_interaction(
        db=db,
        user_id=current_user.id,
        user_message=user_message,
        chat_response=response,
        session_id=request.session_id,
    )
    response["session_id"] = detection.session_id

    return response


@app.post("/daily-checkin", response_model=DailyCheckinResponse)
def daily_checkin(
    request: DailyCheckinRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    note_text = request.note_text.strip()

    if not note_text:
        raise HTTPException(status_code=400, detail="Daily note cannot be empty.")

    user_id = current_user.id
    payload = build_daily_checkin_payload(user_id, note_text)
    checkin = save_daily_checkin(db, user_id, payload)
    return serialize_daily_checkin(checkin)


@app.get("/daily-checkin/history")
def daily_checkin_history(
    user_id: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return build_daily_checkin_history(db, current_user.id)


@app.delete("/daily-checkin/{checkin_id}")
def remove_daily_checkin(
    checkin_id: int,
    user_id: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    deleted = delete_daily_checkin(db, current_user.id, checkin_id)

    if not deleted:
        raise HTTPException(status_code=404, detail="Daily check-in not found.")

    return {
        "status": "deleted",
        "checkin_id": checkin_id,
        "user_id": current_user.id,
    }


@app.get("/dashboard/summary")
def dashboard_summary(
    user_id: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return build_dashboard_summary(db, current_user.id)


@app.get("/dashboard/history")
def dashboard_history(
    user_id: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return build_dashboard_history(db, current_user.id)


@app.get("/chat/history")
def chat_history(
    user_id: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return build_chat_history(db, current_user.id)


@app.delete("/chat/history/{session_id}")
def delete_history_session(
    session_id: int,
    user_id: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    deleted = delete_chat_session(db, current_user.id, session_id)

    if not deleted:
        raise HTTPException(status_code=404, detail="Chat session not found.")

    return {
        "status": "deleted",
        "session_id": session_id,
        "user_id": current_user.id,
    }


@app.delete("/chat/history")
def clear_history(
    user_id: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    deleted_count = clear_chat_history(db, current_user.id)

    return {
        "status": "cleared",
        "deleted_count": deleted_count,
        "user_id": current_user.id,
    }


@app.get("/profile/me")
def get_my_profile(current_user: User = Depends(get_current_user)):
    return serialize_profile(current_user.profile)


@app.put("/profile/me")
def update_my_profile(
    profile_update: ProfileUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    profile = current_user.profile

    update_data = profile_update.model_dump(exclude_unset=True)
    new_email = update_data.get("email")

    if new_email is not None:
        normalized_email = normalize_email(new_email)
        if normalized_email:
            existing_user = (
                db.query(User)
                .filter(User.email == normalized_email, User.id != current_user.id)
                .first()
            )
            if existing_user:
                raise HTTPException(status_code=409, detail="This email is already used by another account.")
            update_data["email"] = normalized_email
            current_user.email = normalized_email

    if "display_name" in update_data:
        current_user.full_name = update_data["display_name"] or current_user.full_name

    for field, value in update_data.items():
        setattr(profile, field, value)

    db.commit()
    db.refresh(profile)

    return serialize_profile(profile)


@app.get("/profile/{user_id}")
def get_profile(
    user_id: str,
    current_user: User = Depends(get_current_user),
):
    return serialize_profile(current_user.profile)


@app.put("/profile/{user_id}")
def update_profile(
    user_id: str,
    profile_update: ProfileUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return update_my_profile(profile_update, db, current_user)
